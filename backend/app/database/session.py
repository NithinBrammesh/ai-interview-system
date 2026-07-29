from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.config import get_database_url

DATABASE_URL = get_database_url()

# connect_args is only needed for SQLite (allows use across threads,
# which FastAPI's dependency injection requires)
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """
    FastAPI dependency: yields a DB session and guarantees it's closed
    after the request, even if an error occurs.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()