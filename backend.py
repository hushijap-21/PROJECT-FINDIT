"""Reusable application and RAG helpers for PROJECTFINDIT."""

from collections import Counter
from datetime import datetime
import json
import math
from pathlib import Path
import re
import sqlite3

from ai import get_ai_reply, get_ai_response_with_tools, get_gemini_api_key
from db import (
    clear_chat_history,
    get_chat_history,
    get_found_items,
    get_lost_items,
    get_match_status,
    insert_chat_message,
    insert_found_item,
    insert_lost_item,
    save_match_score,
    update_match_status as db_update_match_status,
)


POLICY_PATH = Path("data") / "documents" / "lost_and_found_policy.md"
DATABASE_ERROR_MESSAGE = "Local database is unavailable. Please try again later."


def list_lost_reports():
    """Return saved lost reports for selecting match searches."""
    return get_lost_items()


def send_chat_message(user_message):
    """Retrieve evidence, then let Gemini answer or request the one approved tool."""
    if not isinstance(user_message, str) or not user_message.strip():
        return None, "Please enter a message.", [], str(POLICY_PATH), None

    ranked_chunks = retrieve_policy_chunks(user_message)
    evidence_text = "\n\n".join(chunk["text"] for chunk in ranked_chunks)
    reply, tool_call, error = get_ai_response_with_tools(user_message, evidence_text)
    if error:
        return None, error, ranked_chunks, str(POLICY_PATH), None

    if not tool_call:
        return reply, None, ranked_chunks, str(POLICY_PATH), None

    if tool_call["name"] != "create_lost_report":
        return None, "The requested action is not available.", ranked_chunks, str(POLICY_PATH), None

    try:
        arguments = json.loads(tool_call["arguments"])
    except (json.JSONDecodeError, TypeError):
        return None, "Gemini returned invalid report details. Please try again.", ranked_chunks, str(POLICY_PATH), None

    required_fields = {
        "item_name", "category", "color", "location", "description", "lost_at"
    }
    if not isinstance(arguments, dict) or set(arguments) != required_fields:
        return None, "The lost report is missing required fields or contains unexpected fields.", ranked_chunks, str(POLICY_PATH), None

    user_words = set(tokenize(user_message))
    unsupported_fields = []
    for field_name, value in arguments.items():
        if not isinstance(value, str) or not set(tokenize(value)).issubset(user_words):
            unsupported_fields.append(field_name.replace("_", " "))

    if unsupported_fields:
        missing_details = ", ".join(unsupported_fields)
        message = (
            f"I did not create a report. Please provide these details explicitly: "
            f"{missing_details}."
        )
        result = {"success": False, "message": message}
        return message, None, ranked_chunks, str(POLICY_PATH), result

    result = create_lost_report(**arguments)
    if not result["success"]:
        return result["message"], None, ranked_chunks, str(POLICY_PATH), result

    reply = f"Lost report created successfully. Report ID: {result['lost_item_id']}."
    return reply, None, ranked_chunks, str(POLICY_PATH), result


def get_configuration_status():
    """Return whether Gemini API configuration is available."""
    return bool(get_gemini_api_key())


def load_policy_text():
    """Read the public lost-and-found policy document."""
    if not POLICY_PATH.exists():
        return ""
    return POLICY_PATH.read_text(encoding="utf-8")


def split_policy_chunks(policy_text):
    """Split policy text into short paragraph chunks for local search."""
    if not policy_text:
        return []

    chunks = []
    for block in policy_text.split("\n\n"):
        block = block.strip()
        if block:
            chunks.append(block)
    return chunks


def retrieve_policy_chunks(question, limit=3):
    """Rank local policy chunks with simple keyword overlap."""
    chunks = split_policy_chunks(load_policy_text())
    if not chunks:
        return []

    stop_words = {
        "a", "an", "and", "are", "be", "for", "from", "i", "in", "is", "it",
        "of", "on", "or", "should", "the", "to", "what", "when", "where", "with",
    }
    question_words = {
        word for word in question.lower().replace("?", " ").replace("-", " ").split()
        if word.isalpha() and word not in stop_words
    }

    ranked_chunks = []
    for chunk in chunks:
        chunk_words = {
            word for word in chunk.lower().replace("?", " ").replace("-", " ").split()
            if word.isalpha()
        }
        overlap = question_words.intersection(chunk_words)
        score = float(len(overlap))
        if overlap:
            ranked_chunks.append({"text": chunk, "score": score})

    ranked_chunks.sort(key=lambda item: item["score"], reverse=True)
    return ranked_chunks[:limit]


def answer_policy_question(question):
    """Answer from retrieved policy chunks or return a fixed no-answer response."""
    if not isinstance(question, str) or not question.strip():
        return None, "Please enter a message.", [], str(POLICY_PATH)

    ranked_chunks = retrieve_policy_chunks(question)
    if not ranked_chunks:
        return (
            "I could not find that in the lost-and-found policy.",
            None,
            [],
            str(POLICY_PATH),
        )

    evidence_text = "\n\n".join(chunk["text"] for chunk in ranked_chunks)
    answer, error = get_ai_reply(question, evidence_text)
    return answer, error, ranked_chunks, str(POLICY_PATH)


def save_chat_message(session_id, role, message):
    """Save one chat message and report database errors without raising them."""
    created_at = datetime.now().isoformat(timespec="seconds")
    try:
        insert_chat_message(session_id, role, message, created_at)
        return True, None
    except (sqlite3.Error, OSError):
        return False, DATABASE_ERROR_MESSAGE


def load_chat_history(session_id):
    """Load saved chat messages or return a friendly database error."""
    try:
        return get_chat_history(session_id), None
    except (sqlite3.Error, OSError):
        return None, DATABASE_ERROR_MESSAGE


def clear_chat(session_id):
    """Clear saved chat messages and report database errors."""
    try:
        clear_chat_history(session_id)
        return True, None
    except (sqlite3.Error, OSError):
        return False, DATABASE_ERROR_MESSAGE


def create_lost_report(item_name, category, color, location, description, lost_at):
    """Validate and save one lost-item report."""
    values = {
        "item_name": item_name,
        "category": category,
        "color": color,
        "location": location,
        "description": description,
        "lost_at": lost_at,
    }

    for field_name, value in values.items():
        if not isinstance(value, str) or not value.strip():
            return {"success": False, "message": f"Please enter {field_name.replace('_', ' ')}."}

    if len(item_name.strip()) > 100:
        return {"success": False, "message": "Item name must be 100 characters or fewer."}
    if len(description.strip()) > 1000:
        return {"success": False, "message": "Description must be 1000 characters or fewer."}

    created_at = datetime.now().isoformat(timespec="seconds")
    try:
        lost_item_id = insert_lost_item(
            item_name.strip(),
            category.strip(),
            color.strip(),
            location.strip(),
            description.strip(),
            lost_at.strip(),
            created_at,
        )
    except (sqlite3.Error, OSError):
        return {"success": False, "message": DATABASE_ERROR_MESSAGE}

    return {
        "success": True,
        "lost_item_id": lost_item_id,
        "message": "Lost report created.",
    }


def create_found_report(item_name, category, color, location, description, found_at):
    """Validate and save one found-item report."""
    values = {
        "item_name": item_name,
        "category": category,
        "color": color,
        "location": location,
        "description": description,
        "found_at": found_at,
    }

    for field_name, value in values.items():
        if not isinstance(value, str) or not value.strip():
            return {"success": False, "message": f"Please enter {field_name.replace('_', ' ')}."}

    if len(item_name.strip()) > 100:
        return {"success": False, "message": "Item name must be 100 characters or fewer."}
    if len(description.strip()) > 1000:
        return {"success": False, "message": "Description must be 1000 characters or fewer."}

    created_at = datetime.now().isoformat(timespec="seconds")
    try:
        found_item_id = insert_found_item(
            item_name.strip(),
            category.strip(),
            color.strip(),
            location.strip(),
            description.strip(),
            found_at.strip(),
            created_at,
        )
    except (sqlite3.Error, OSError):
        return {"success": False, "message": DATABASE_ERROR_MESSAGE}

    return {
        "success": True,
        "found_item_id": found_item_id,
        "message": "Found report created.",
    }


def tokenize(text):
    """Return lowercase word tokens from item text."""
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def tfidf_vectors(texts):
    """Build simple TF-IDF vectors for a small list of report texts."""
    token_lists = [tokenize(text) for text in texts]
    document_count = len(token_lists)
    document_frequency = Counter()

    for tokens in token_lists:
        document_frequency.update(set(tokens))

    vectors = []
    for tokens in token_lists:
        term_counts = Counter(tokens)
        vector = {}
        for term, count in term_counts.items():
            inverse_frequency = math.log((1 + document_count) / (1 + document_frequency[term])) + 1
            vector[term] = count * inverse_frequency
        vectors.append(vector)
    return vectors


def cosine_similarity(first_vector, second_vector):
    """Return cosine similarity for two sparse TF-IDF vectors."""
    first_length = math.sqrt(sum(value * value for value in first_vector.values()))
    second_length = math.sqrt(sum(value * value for value in second_vector.values()))
    if not first_length or not second_length:
        return 0.0

    shared_terms = set(first_vector).intersection(second_vector)
    dot_product = sum(first_vector[term] * second_vector[term] for term in shared_terms)
    return dot_product / (first_length * second_length)


def field_similarity(first_value, second_value):
    """Return token overlap between two structured field values."""
    first_tokens = set(tokenize(first_value))
    second_tokens = set(tokenize(second_value))
    if not first_tokens or not second_tokens:
        return 0.0
    return len(first_tokens.intersection(second_tokens)) / len(first_tokens.union(second_tokens))


def rank_matches(lost_item_id, limit=10):
    """Rank found reports, persist scores, and return a friendly database failure."""
    try:
        lost_items = get_lost_items()
        lost_item = next((item for item in lost_items if item["id"] == lost_item_id), None)
        if lost_item is None:
            return {"success": False, "message": "Lost report was not found.", "matches": []}

        found_items = get_found_items()
        if not found_items:
            return {"success": True, "message": "No found reports are available yet.", "matches": []}

        report_texts = [
            f"{item['item_name']} {item['description']}"
            for item in [lost_item] + found_items
        ]
        vectors = tfidf_vectors(report_texts)
        lost_vector = vectors[0]
        now = datetime.now().isoformat(timespec="seconds")
        ranked = []

        for index, found_item in enumerate(found_items, start=1):
            text_score = cosine_similarity(lost_vector, vectors[index])
            category_score = field_similarity(lost_item["category"], found_item["category"])
            color_score = field_similarity(lost_item["color"], found_item["color"])
            location_score = field_similarity(lost_item["location"], found_item["location"])
            time_score = 1.0 if lost_item["lost_at"][:10] == found_item["found_at"][:10] else 0.0

            structured_score = (
                category_score * 0.35
                + color_score * 0.25
                + location_score * 0.30
                + time_score * 0.10
            )
            score = min(1.0, text_score * 0.65 + structured_score * 0.35)
            score = round(score, 4)

            shared_details = []
            for field_name, field_score in (
                ("category", category_score),
                ("color", color_score),
                ("location", location_score),
                ("date", time_score),
            ):
                if field_score > 0:
                    shared_details.append(field_name)

            if score > 0:
                match_id = save_match_score(lost_item_id, found_item["id"], score, now)
                ranked.append({
                    "match_id": match_id,
                    "lost_item_id": lost_item_id,
                    "found_item_id": found_item["id"],
                    "item_name": found_item["item_name"],
                    "category": found_item["category"],
                    "color": found_item["color"],
                    "location": found_item["location"],
                    "description": found_item["description"],
                    "found_at": found_item["found_at"],
                    "score": score,
                    "shared_details": shared_details,
                    "status": get_match_status(match_id) or "pending",
                })

        ranked.sort(key=lambda match: match["score"], reverse=True)
        return {"success": True, "message": "Matches ranked.", "matches": ranked[:limit]}
    except (sqlite3.Error, OSError):
        return {"success": False, "message": DATABASE_ERROR_MESSAGE, "matches": []}


def change_match_status(match_id, status):
    """Validate and persist an operator's review status for a match."""
    valid_statuses = ("pending", "confirmed", "rejected")

    if not isinstance(match_id, int) or match_id < 1:
        return {"success": False, "message": "Match was not found."}

    if not isinstance(status, str) or status not in valid_statuses:
        return {
            "success": False,
            "message": "Status must be pending, confirmed, or rejected.",
        }

    try:
        updated = db_update_match_status(match_id, status)
    except (sqlite3.Error, OSError):
        return {"success": False, "message": DATABASE_ERROR_MESSAGE}

    if not updated:
        return {"success": False, "message": "Match was not found."}

    return {
        "success": True,
        "match_id": match_id,
        "status": status,
        "message": "Match status updated.",
    }
