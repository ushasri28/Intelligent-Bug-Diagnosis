
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agents.orchestrator import BugOrchestrator


app = FastAPI(
    title="Intelligent Bug Diagnosis API",
    description="REST API for AI-based bug diagnosis using multiple agents",
    version="1.0.0"
)

orchestrator = BugOrchestrator()

SQLITE_PATH = Path("database/bug_history.db")


# ==================================================
# REQUEST MODELS
# ==================================================

class BugRequest(BaseModel):
    error_message: Optional[str] = ""
    source_code: Optional[str] = ""
    file_content: Optional[str] = ""
    log_text: Optional[str] = ""
    file_name: Optional[str] = ""


# ==================================================
# RESPONSE MODELS
# ==================================================

class BugHistoryRecord(BaseModel):
    bug_id: str
    error_message: str
    source_code: str
    file_name: str
    file_content: str
    submitted_at: str


class BugHistoryResponse(BaseModel):
    total: int
    bugs: List[BugHistoryRecord]


# ==================================================
# DATABASE CONNECTION
# ==================================================

def get_connection():
    SQLITE_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(SQLITE_PATH)


# ==================================================
# HOME AND HEALTH
# ==================================================

@app.get("/")
def home():
    return {
        "message": "Intelligent Bug Diagnosis API is running",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Bug Diagnosis API"
    }


# ==================================================
# BUG ANALYSIS
# ==================================================

@app.post("/analyze-bug")
def analyze_bug(request: BugRequest):

    if not any([
        (request.error_message or "").strip(),
        (request.source_code or "").strip(),
        (request.file_content or "").strip(),
        (request.log_text or "").strip()
    ]):
        raise HTTPException(
            status_code=400,
            detail="Please provide bug information."
        )

    try:
        result = orchestrator.analyze_bug(
            error_message=request.error_message or "",
            source_code=request.source_code or "",
            file_content=request.file_content or "",
            log_text=request.log_text or ""
        )

        if result.get("status") == "completed":

            bug_id = str(uuid.uuid4())[:8]

            submitted_at = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            conn = get_connection()

            try:
                conn.execute("""
                    INSERT INTO bug_reports
                    (bug_id, error_message, source_code,
                     file_name, file_content, submitted_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    bug_id,
                    request.error_message or "",
                    request.source_code or "",
                    request.file_name or "",
                    request.file_content or "",
                    submitted_at
                ))

                conn.commit()

            finally:
                conn.close()

            result["bug_id"] = bug_id
            result["submitted_at"] = submitted_at

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# ==================================================
# BUG HISTORY
# ==================================================

@app.get(
    "/bug-history",
    response_model=BugHistoryResponse
)
def bug_history():

    try:
        conn = get_connection()
        conn.row_factory = sqlite3.Row

        try:
            records = conn.execute("""
                SELECT bug_id, error_message, source_code,
                       file_name, file_content, submitted_at
                FROM bug_reports
                ORDER BY submitted_at DESC
            """).fetchall()

            return {
                "total": len(records),
                "bugs": [dict(record) for record in records]
            }

        finally:
            conn.close()

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
