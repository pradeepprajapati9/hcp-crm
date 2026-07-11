"""The five LangGraph tools.

Mandatory (per assignment): log_interaction, edit_interaction.
Extra: get_interaction, list_interactions, delete_interaction.
Each tool opens its own short-lived DB session.
"""
import json
from typing import Optional

from langchain_core.tools import tool

from .. import crud
from ..database import SessionLocal
from .llm import enrich_notes


def _session():
    return SessionLocal()


@tool
def log_interaction(
    hcp_name: str,
    raw_notes: str,
    interaction_type: str = "Meeting",
    interaction_date: Optional[str] = None,
) -> str:
    """Log a new interaction with a Healthcare Professional (HCP).

    Pass the HCP's name and the free-text raw notes of what happened. The tool
    uses the LLM to auto-generate a summary, sentiment, key topics/entities and
    products discussed, then saves everything to the database.

    Args:
        hcp_name: Name of the doctor / healthcare professional.
        raw_notes: Free-text notes describing the interaction.
        interaction_type: Meeting, Call, Email, or Conference.
        interaction_date: ISO date (YYYY-MM-DD); optional.
    """
    enriched = enrich_notes(raw_notes)
    db = _session()
    try:
        obj = crud.create_interaction(
            db,
            {
                "hcp_name": hcp_name,
                "interaction_type": interaction_type,
                "interaction_date": interaction_date,
                "raw_notes": raw_notes,
                "summary": enriched.get("summary"),
                "sentiment": enriched.get("sentiment"),
                "key_topics": enriched.get("key_topics"),
                "products_discussed": enriched.get("products_discussed"),
                "follow_up": enriched.get("follow_up"),
            },
        )
        return json.dumps({"status": "logged", "interaction": obj.to_dict()})
    finally:
        db.close()


@tool
def edit_interaction(interaction_id: int, updates: str) -> str:
    """Edit / update an existing logged interaction.

    Args:
        interaction_id: The id of the interaction to modify.
        updates: A JSON object string of fields to change, e.g.
            '{"sentiment": "Positive", "follow_up": "Send dosage brochure"}'.
            Valid fields: hcp_name, interaction_type, interaction_date,
            products_discussed, sentiment, summary, key_topics, follow_up,
            raw_notes.
    """
    try:
        data = json.loads(updates) if isinstance(updates, str) else dict(updates)
    except Exception:  # noqa: BLE001
        return json.dumps({"status": "error", "message": "updates must be valid JSON"})
    db = _session()
    try:
        obj = crud.update_interaction(db, interaction_id, data)
        if not obj:
            return json.dumps({"status": "error", "message": f"id {interaction_id} not found"})
        return json.dumps({"status": "updated", "interaction": obj.to_dict()})
    finally:
        db.close()


@tool
def get_interaction(interaction_id: int) -> str:
    """Fetch a single interaction by its id."""
    db = _session()
    try:
        obj = crud.get_interaction(db, interaction_id)
        if not obj:
            return json.dumps({"status": "error", "message": f"id {interaction_id} not found"})
        return json.dumps({"status": "ok", "interaction": obj.to_dict()})
    finally:
        db.close()


@tool
def list_interactions(query: str = "") -> str:
    """List interactions. If a search query is given, filter by HCP name,
    summary, topics or products; otherwise return the most recent ones."""
    db = _session()
    try:
        rows = crud.search_interactions(db, query) if query else crud.list_interactions(db)
        return json.dumps({"status": "ok", "count": len(rows), "interactions": [r.to_dict() for r in rows]})
    finally:
        db.close()


@tool
def delete_interaction(interaction_id: int) -> str:
    """Delete an interaction by its id."""
    db = _session()
    try:
        ok = crud.delete_interaction(db, interaction_id)
        if not ok:
            return json.dumps({"status": "error", "message": f"id {interaction_id} not found"})
        return json.dumps({"status": "deleted", "id": interaction_id})
    finally:
        db.close()


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    get_interaction,
    list_interactions,
    delete_interaction,
]
