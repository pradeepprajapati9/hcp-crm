"""Plain DB helpers, shared by REST routes and LangGraph tools."""
import re

from sqlalchemy.orm import Session

from . import models


def create_interaction(db: Session, data: dict) -> models.Interaction:
    obj = models.Interaction(**data)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def get_interaction(db: Session, interaction_id: int):
    return db.query(models.Interaction).filter(models.Interaction.id == interaction_id).first()


def list_interactions(db: Session, limit: int = 100):
    return (
        db.query(models.Interaction)
        .order_by(models.Interaction.id.desc())
        .limit(limit)
        .all()
    )


def search_interactions(db: Session, query: str, limit: int = 50):
    # The agent passes the rep's words through as typed, so "Dr.Rao" must still
    # find "Dr. Rao". Split on punctuation and require every word to appear.
    words = [w for w in re.split(r"[^A-Za-z0-9]+", query) if w]
    if not words:
        return list_interactions(db, limit)
    q = db.query(models.Interaction)
    for w in words:
        like = f"%{w}%"
        q = q.filter(
            (models.Interaction.hcp_name.like(like))
            | (models.Interaction.summary.like(like))
            | (models.Interaction.key_topics.like(like))
            | (models.Interaction.products_discussed.like(like))
        )
    return q.order_by(models.Interaction.id.desc()).limit(limit).all()


def update_interaction(db: Session, interaction_id: int, data: dict):
    obj = get_interaction(db, interaction_id)
    if not obj:
        return None
    for k, v in data.items():
        if v is not None:
            setattr(obj, k, v)
    db.commit()
    db.refresh(obj)
    return obj


def delete_interaction(db: Session, interaction_id: int) -> bool:
    obj = get_interaction(db, interaction_id)
    if not obj:
        return False
    db.delete(obj)
    db.commit()
    return True
