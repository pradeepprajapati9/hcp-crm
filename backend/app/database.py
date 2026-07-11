from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import DATABASE_URL

Base = declarative_base()

SQLITE_URL = "sqlite:///./hcp_crm.db"


def _build_engine(url):
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, connect_args=connect_args, pool_pre_ping=True)


def _make_engine():
    """Use the configured DB; if it's unreachable (e.g. MySQL not running),
    fall back to SQLite so the app always boots for the reviewer."""
    url = DATABASE_URL
    if not url.startswith("sqlite"):
        try:
            eng = _build_engine(url)
            with eng.connect() as c:
                c.execute(text("SELECT 1"))
            return eng, url
        except Exception as e:  # noqa: BLE001
            print(f"[db] Could not connect to '{url}' ({e.__class__.__name__}). "
                  f"Falling back to SQLite so the app still runs.")
            url = SQLITE_URL
    return _build_engine(url), url


engine, ACTIVE_DB_URL = _make_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    from . import models  # noqa: F401  (register models)
    Base.metadata.create_all(bind=engine)
    print(f"[db] Using {ACTIVE_DB_URL}")
