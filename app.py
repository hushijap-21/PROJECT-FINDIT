"""Streamlit interface for PROJECTFINDIT reports, chat, and matches."""

import sqlite3
import uuid

import streamlit as st

from backend import (
    change_match_status,
    clear_chat,
    create_found_report,
    create_lost_report,
    get_configuration_status,
    list_lost_reports,
    load_chat_history,
    rank_matches,
    save_chat_message,
    send_chat_message,
)
from db import initialize_database


st.set_page_config(
    page_title="PROJECTFINDIT",
    page_icon=":material/search:",
    layout="wide",
)


try:
    initialize_database()
except (sqlite3.Error, OSError):
    st.error("The local database is unavailable. Restart the app or check its data folder.")
    st.stop()

if "chat_session_id" not in st.session_state:
    st.session_state.chat_session_id = str(uuid.uuid4())

if "ranked_matches" not in st.session_state:
    st.session_state.ranked_matches = []
if "ranked_matches_lost_id" not in st.session_state:
    st.session_state.ranked_matches_lost_id = None


def home_page():
    """Show a simple welcome page and links into the main workflows."""
    st.title("PROJECTFINDIT")
    st.subheader("The smart lost-and-found network")
    st.write(
        "Report a lost or found item, review possible matches, or ask about "
        "campus lost-and-found procedures."
    )

    if get_configuration_status():
        st.success("AI assistant is ready for policy questions.")
    else:
        st.info("AI chat is not configured. Reports and matching remain available.")

    st.header("Get started")
    st.caption("Choose a task from the sidebar to continue.")
    cards = st.grid("auto", min_column_width=220, gap="medium")
    with cards.container(border=True):
        st.subheader("Report an item")
        st.write("Add a lost or found item report with public, non-sensitive details.")
        st.page_link(pages[2], label="Report a lost item", icon=":material/assignment_late:")
        st.page_link(pages[3], label="Report a found item", icon=":material/inventory_2:")
    with cards.container(border=True):
        st.subheader("Review possible matches")
        st.write("See ranked suggestions and set a match to pending, confirmed, or rejected.")
        st.page_link(pages[4], label="View matches", icon=":material/search:")
    with cards.container(border=True):
        st.subheader("Ask the assistant")
        st.write("Ask questions grounded in the local campus lost-and-found policy.")
        st.page_link(pages[1], label="Open chat", icon=":material/chat:")

    st.caption("Use synthetic or public item details only. Do not enter contact information.")


def chat_page():
    """Show saved chat history and handle new policy questions."""
    st.title("Chat", icon=":material/chat:")
    st.caption("Ask about reporting or found-item procedures. Answers use the local policy document.")

    if get_configuration_status():
        st.success("AI assistant is ready.")
    else:
        st.warning("Gemini is not configured. Chat needs an API key; reports and matching still work.")

    if st.button("Clear chat", key="clear_chat_button", icon=":material/delete:"):
        cleared, clear_error = clear_chat(st.session_state.chat_session_id)
        if cleared:
            st.session_state.chat_clear_notice = "Chat history cleared."
        else:
            st.session_state.chat_clear_error = clear_error
        st.rerun()

    if notice := st.session_state.pop("chat_clear_notice", None):
        st.success(notice)
    if clear_error := st.session_state.pop("chat_clear_error", None):
        st.error(clear_error)

    chat_history, history_error = load_chat_history(st.session_state.chat_session_id)
    if history_error:
        st.error(history_error)
    elif chat_history:
        for chat in chat_history:
            with st.chat_message("user" if chat["role"] == "user" else "assistant"):
                st.markdown(chat["message"])
    else:
        with st.container(border=True):
            st.subheader("Start a conversation")
            st.write("Try asking where found items should be handed in or how to report a lost item.")

    prompt = st.chat_input("Ask about campus lost-and-found procedures")
    if prompt:
        trimmed_message = prompt.strip()
        saved, save_error = save_chat_message(
            st.session_state.chat_session_id,
            "user",
            trimmed_message,
        )
        if not saved:
            st.error(save_error)
        else:
            reply, error_message, evidence, source, tool_result = send_chat_message(trimmed_message)
            if error_message:
                st.error(error_message)
            else:
                assistant_saved, assistant_save_error = save_chat_message(
                    st.session_state.chat_session_id,
                    "assistant",
                    reply,
                )
                if tool_result and tool_result.get("success"):
                    st.success(f"Lost report created. Report ID: {tool_result['lost_item_id']}.")
                if not assistant_saved:
                    st.warning("The reply is shown below, but it could not be saved to chat history.")
                if evidence:
                    with st.expander("Policy evidence", icon=":material/menu_book:"):
                        st.caption(source)
                        for chunk in evidence:
                            st.markdown(chunk["text"])
                st.rerun()


def report_page(report_type):
    """Render and process one lost or found item form."""
    is_lost = report_type == "lost"
    heading = "Report a lost item" if is_lost else "Report a found item"
    icon = ":material/assignment_late:" if is_lost else ":material/inventory_2:"
    st.title(heading, icon=icon)
    st.caption("Share item details only. Do not enter names, phone numbers, emails, or other personal information.")

    with st.container(border=True):
        st.subheader("Item details")
        with st.form(f"{report_type}_report_form"):
            item_name = st.text_input(
                "Item name",
                placeholder="Black backpack",
                key=f"{report_type}_item_name",
            )
            category = st.selectbox(
                "Category",
                ["Bag", "Electronics", "Clothing", "Keys", "Documents", "Other"],
                key=f"{report_type}_category",
            )
            first_col, second_col = st.columns(2, gap="medium")
            with first_col:
                color = st.text_input("Color", placeholder="Black", key=f"{report_type}_color")
                location_label = "Lost location" if is_lost else "Found location"
                location = st.text_input(
                    location_label,
                    placeholder="Library entrance",
                    key=f"{report_type}_location",
                )
            with second_col:
                time_label = "Lost date and time" if is_lost else "Found date and time"
                item_time = st.text_input(
                    time_label,
                    placeholder="2026-12-17 16:00",
                    key=f"{report_type}_time",
                )
                description = st.text_area(
                    "Description",
                    placeholder="Distinctive details, such as a red keychain on the front zipper",
                    key=f"{report_type}_description",
                    height=100,
                )
            submitted = st.form_submit_button(
                "Submit lost report" if is_lost else "Submit found report",
                type="primary",
                icon=":material/save:",
                width="stretch",
            )

    if submitted:
        if is_lost:
            result = create_lost_report(
                item_name,
                category,
                color,
                location,
                description,
                item_time,
            )
            record_id_key = "lost_item_id"
            saved_label = "Lost report saved"
        else:
            result = create_found_report(
                item_name,
                category,
                color,
                location,
                description,
                item_time,
            )
            record_id_key = "found_item_id"
            saved_label = "Found report saved"

        if result["success"]:
            st.success(f"{saved_label}. Report ID: {result[record_id_key]}.")
        else:
            st.error(result["message"])


def matches_page():
    """Show ranked matches and allow review status updates."""
    st.title("View matches", icon=":material/search:")
    st.caption("Review ranked suggestions. A match score is not automatic confirmation of ownership.")

    try:
        lost_reports = list_lost_reports()
    except (sqlite3.Error, OSError):
        st.error("Lost reports cannot be loaded because the database is unavailable.")
        return

    if not lost_reports:
        st.info("No lost reports yet. Submit a lost-item report to begin matching.")
        st.page_link(pages[2], label="Report a lost item", icon=":material/assignment_late:")
        return

    selected_lost_id = st.selectbox(
        "Choose a lost-item report",
        options=[report["id"] for report in lost_reports],
        format_func=lambda report_id: next(
            f"#{report['id']} — {report['item_name']} ({report['color']}, {report['location']})"
            for report in lost_reports
            if report["id"] == report_id
        ),
        key="match_lost_item_id",
    )

    if st.button("Find matches", key="find_matches_button", type="primary", icon=":material/search:"):
        result = rank_matches(selected_lost_id)
        if not result["success"]:
            st.session_state.ranked_matches = []
            st.session_state.ranked_matches_lost_id = None
            st.error(result["message"])
        else:
            st.session_state.ranked_matches = result["matches"]
            st.session_state.ranked_matches_lost_id = selected_lost_id

    if st.session_state.ranked_matches_lost_id != selected_lost_id:
        st.info("Choose a report and select **Find matches** to see ranked suggestions.")
        return

    matches = st.session_state.ranked_matches
    if not matches:
        st.info("No likely matches found yet. Add a found-item report and search again.")
        st.page_link(pages[3], label="Report a found item", icon=":material/inventory_2:")
        return

    st.subheader(f"{len(matches)} possible match{'es' if len(matches) != 1 else ''}")
    for match in matches:
        with st.container(border=True):
            details_col, score_col = st.columns([3, 1], vertical_alignment="center", gap="medium")
            with details_col:
                st.subheader(match["item_name"])
                st.caption(f"{match['category']} · {match['color']} · {match['location']}")
            with score_col:
                st.metric("Match score", f"{match['score']:.0%}")

            st.write(match["description"])
            shared_details = ", ".join(match["shared_details"]) or "item description"
            st.caption(f"Shared details: {shared_details}")
            st.caption(f"Found: {match['found_at']}")

            statuses = ["pending", "confirmed", "rejected"]
            status = match.get("status", "pending")
            status_col, button_col = st.columns([2, 1], vertical_alignment="bottom")
            with status_col:
                selected_status = st.selectbox(
                    "Review status",
                    statuses,
                    index=statuses.index(status) if status in statuses else 0,
                    key=f"match_status_{match['match_id']}",
                )
            with button_col:
                if st.button(
                    "Save status",
                    key=f"update_status_{match['match_id']}",
                    icon=":material/save:",
                    width="stretch",
                ):
                    result = change_match_status(match["match_id"], selected_status)
                    if result["success"]:
                        match["status"] = selected_status
                        st.session_state.match_status_notice = result["message"]
                        st.rerun()
                    else:
                        st.error(result["message"])

    if notice := st.session_state.pop("match_status_notice", None):
        st.success(notice)


def run_page(page_name):
    """Dispatch the selected sidebar page without moving business logic."""
    st.title("PROJECTFINDIT")
    st.caption("The smart lost-and-found network")

    if page_name == "Home":
        home_page()
    elif page_name == "Chat":
        chat_page()
    elif page_name == "Report Lost Item":
        report_page("lost")
    elif page_name == "Report Found Item":
        report_page("found")
    else:
        matches_page()


pages = [
    st.Page(
        lambda: run_page("Home"),
        title="Home",
        icon=":material/home:",
        url_path="home",
        default=True,
        help="Start here to learn about PROJECTFINDIT and open its main lost-and-found workflows.",
    ),
    st.Page(
        lambda: run_page("Chat"),
        title="Chat",
        icon=":material/chat:",
        url_path="chat",
        help="Ask questions grounded in the local lost-and-found policy and review your saved conversation.",
    ),
    st.Page(
        lambda: run_page("Report Lost Item"),
        title="Report Lost Item",
        icon=":material/assignment_late:",
        url_path="report-lost-item",
        help="Submit public details about an item you lost so the app can search for possible matches.",
    ),
    st.Page(
        lambda: run_page("Report Found Item"),
        title="Report Found Item",
        icon=":material/inventory_2:",
        url_path="report-found-item",
        help="Submit public details about an item found on campus so it can be matched to a report.",
    ),
    st.Page(
        lambda: run_page("View Matches"),
        title="View Matches",
        icon=":material/search:",
        url_path="view-matches",
        help="Rank found-item candidates for a lost report and save a pending, confirmed, or rejected review status.",
    ),
]

with st.sidebar:
    st.title("PROJECTFINDIT", icon=":material/search:")
    st.caption("Campus lost-and-found")
    st.write("Use public or synthetic item details only.")

page = st.navigation(pages, position="sidebar")
page.run()
