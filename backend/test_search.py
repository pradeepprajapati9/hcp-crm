"""Search must survive how a rep actually types a name.

Run: python test_search.py   (also works under pytest)
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import crud
from app.database import Base


def _db():
    eng = create_engine("sqlite://", connect_args={"check_same_thread": False})
    Base.metadata.create_all(eng)
    return sessionmaker(bind=eng)()


def test_search():
    db = _db()
    crud.create_interaction(db, {"hcp_name": "Dr. Rao", "summary": "Liked the trial data",
                                 "products_discussed": "CardioX", "key_topics": "pricing"})
    crud.create_interaction(db, {"hcp_name": "Dr. Mehta", "products_discussed": "NeuroZ"})

    names = lambda q: [r.hcp_name for r in crud.search_interactions(db, q)]

    assert names("Dr.Rao") == ["Dr. Rao"]      # the bug: no space, DB has one
    assert names("Dr. Rao") == ["Dr. Rao"]     # still works the normal way
    assert names("rao") == ["Dr. Rao"]         # single word
    assert names("CardioX") == ["Dr. Rao"]     # other columns still searched
    assert names("pricing") == ["Dr. Rao"]
    assert names("Dr.Gupta") == []             # every word must match - no false hit
    assert len(names("...")) == 2              # punctuation-only = list everything
    print("search self-check OK")


if __name__ == "__main__":
    test_search()
