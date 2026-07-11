from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import crud, schemas
from .database import get_db, init_db
from .graph.agent import run_agent
from .graph.llm import enrich_notes

app = FastAPI(title="HCP CRM API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup():
    init_db()


@app.get("/")
def health():
    return {"status": "ok", "service": "HCP CRM API"}


# ---------- Structured form / REST endpoints ----------

@app.post("/interactions")
def create_interaction(payload: schemas.InteractionCreate, db: Session = Depends(get_db)):
    data = payload.model_dump()
    # If the form left summary/entities blank but has notes, enrich via LLM.
    if data.get("raw_notes") and not data.get("summary"):
        enriched = enrich_notes(data["raw_notes"])
        for k in ("summary", "sentiment", "key_topics", "products_discussed", "follow_up"):
            if not data.get(k) and enriched.get(k):
                data[k] = enriched[k]
    obj = crud.create_interaction(db, data)
    return obj.to_dict()


@app.get("/interactions")
def list_interactions(q: str = "", db: Session = Depends(get_db)):
    rows = crud.search_interactions(db, q) if q else crud.list_interactions(db)
    return [r.to_dict() for r in rows]


@app.get("/interactions/{interaction_id}")
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    obj = crud.get_interaction(db, interaction_id)
    if not obj:
        raise HTTPException(404, "Interaction not found")
    return obj.to_dict()


@app.put("/interactions/{interaction_id}")
def update_interaction(
    interaction_id: int, payload: schemas.InteractionUpdate, db: Session = Depends(get_db)
):
    obj = crud.update_interaction(db, interaction_id, payload.model_dump(exclude_unset=True))
    if not obj:
        raise HTTPException(404, "Interaction not found")
    return obj.to_dict()


@app.delete("/interactions/{interaction_id}")
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    if not crud.delete_interaction(db, interaction_id):
        raise HTTPException(404, "Interaction not found")
    return {"status": "deleted", "id": interaction_id}


# ---------- Conversational / LangGraph endpoint ----------

@app.post("/chat")
def chat(payload: schemas.ChatRequest):
    if not payload.message.strip():
        raise HTTPException(400, "message is empty")
    try:
        return run_agent(payload.message)
    except Exception as e:  # noqa: BLE001
        # Surface the real reason (bad/missing Groq key, model issue, etc.)
        return {"reply": f"AI error: {e.__class__.__name__}: {e}", "tool_calls": []}
