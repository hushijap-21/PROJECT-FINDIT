"""FastAPI endpoints for PROJECTFINDIT reports and matches."""

import sqlite3

from fastapi import FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

import backend
from db import get_table_names, initialize_database


app = FastAPI(title="PROJECTFINDIT API", version="1.0")


class LostReportRequest(BaseModel):
    item_name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    color: str = Field(min_length=1, max_length=50)
    location: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=1000)
    lost_at: str = Field(min_length=1, max_length=50)


class FoundReportRequest(BaseModel):
    item_name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    color: str = Field(min_length=1, max_length=50)
    location: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=1000)
    found_at: str = Field(min_length=1, max_length=50)


class MatchStatusRequest(BaseModel):
    status: str = Field(min_length=1, max_length=20)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, error):
    """Return 400 for invalid request bodies as documented in the SRS."""
    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            "message": "Invalid request. Check required fields and field lengths.",
            "details": jsonable_encoder(error.errors()),
        },
    )


@app.get("/api/health")
def health_check():
    """Confirm the API can reach the SQLite database."""
    try:
        initialize_database()
        get_table_names()
        return {"status": "ok", "database": "connected"}
    except (sqlite3.Error, OSError):
        raise HTTPException(status_code=503, detail="Database is unavailable.")


@app.post("/api/reports/lost", status_code=201)
def create_lost_report(request: LostReportRequest):
    """Create a lost-item report through the shared backend validation."""
    try:
        result = backend.create_lost_report(
            request.item_name,
            request.category,
            request.color,
            request.location,
            request.description,
            request.lost_at,
        )
    except (sqlite3.Error, OSError):
        raise HTTPException(status_code=500, detail="Database write failed. Please try again.")

    if not result["success"]:
        if result["message"] == backend.DATABASE_ERROR_MESSAGE:
            raise HTTPException(status_code=500, detail="Database write failed. Please try again.")
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@app.post("/api/reports/found", status_code=201)
def create_found_report(request: FoundReportRequest):
    """Create a found-item report through the shared backend validation."""
    try:
        result = backend.create_found_report(
            request.item_name,
            request.category,
            request.color,
            request.location,
            request.description,
            request.found_at,
        )
    except (sqlite3.Error, OSError):
        raise HTTPException(status_code=500, detail="Database write failed. Please try again.")

    if not result["success"]:
        if result["message"] == backend.DATABASE_ERROR_MESSAGE:
            raise HTTPException(status_code=500, detail="Database write failed. Please try again.")
        raise HTTPException(status_code=400, detail=result["message"])
    return result


@app.get("/api/matches/{lost_item_id}")
def get_matches(lost_item_id: int):
    """Return ranked found-item candidates for one lost report."""
    try:
        initialize_database()
        result = backend.rank_matches(lost_item_id)
    except (sqlite3.Error, OSError):
        raise HTTPException(status_code=503, detail="Match search is unavailable. Please try again.")

    if not result["success"]:
        if result["message"] == backend.DATABASE_ERROR_MESSAGE:
            raise HTTPException(status_code=503, detail="Match search is unavailable. Please try again.")
        raise HTTPException(status_code=404, detail=result["message"])

    return {
        "lost_item_id": lost_item_id,
        "matches": [
            {
                "match_id": match["match_id"],
                "found_item_id": match["found_item_id"],
                "score": match["score"],
                "status": match["status"],
                "item_name": match["item_name"],
                "location": match["location"],
            }
            for match in result["matches"]
        ],
    }


@app.patch("/api/matches/{match_id}/status")
def update_match_status(match_id: int, request: MatchStatusRequest):
    """Update a match review status through the shared backend."""
    try:
        initialize_database()
        result = backend.change_match_status(match_id, request.status)
    except (sqlite3.Error, OSError):
        raise HTTPException(status_code=503, detail="Database is unavailable.")

    if not result["success"]:
        if result["message"] == "Match was not found.":
            raise HTTPException(status_code=404, detail=result["message"])
        raise HTTPException(status_code=400, detail=result["message"])

    return result
