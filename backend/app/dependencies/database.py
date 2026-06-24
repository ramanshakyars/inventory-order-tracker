from typing import Generator
from sqlalchemy.orm import Session
from app.database.connection import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """
    Dependency that provides a SQLAlchemy database session.
    Ensures the session is always closed after the request, even on error.
    """
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
