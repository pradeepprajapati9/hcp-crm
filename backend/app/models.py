from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Integer, String, Text

from .database import Base


def _now():
    return datetime.now(timezone.utc)


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String(255), nullable=False)
    interaction_type = Column(String(64), default="Meeting")  # Meeting/Call/Email/Conference
    interaction_date = Column(String(32), nullable=True)       # ISO date string
    products_discussed = Column(Text, nullable=True)
    sentiment = Column(String(32), nullable=True)              # Positive/Neutral/Negative
    summary = Column(Text, nullable=True)
    key_topics = Column(Text, nullable=True)                   # comma-separated entities
    follow_up = Column(Text, nullable=True)
    raw_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_now)
    updated_at = Column(DateTime, default=_now, onupdate=_now)

    def to_dict(self):
        return {
            "id": self.id,
            "hcp_name": self.hcp_name,
            "interaction_type": self.interaction_type,
            "interaction_date": self.interaction_date,
            "products_discussed": self.products_discussed,
            "sentiment": self.sentiment,
            "summary": self.summary,
            "key_topics": self.key_topics,
            "follow_up": self.follow_up,
            "raw_notes": self.raw_notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
