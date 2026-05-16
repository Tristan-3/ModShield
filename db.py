import logging
import os
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String, Text, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@db:5432/postgres")

engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
Base = declarative_base()


class PredictionRecord(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    prediction = Column(String(32), nullable=False)
    confidence = Column(Float, nullable=False)
    raw_prediction = Column(String(32), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def save_prediction(text: str, prediction: str, confidence: float, raw_prediction: str) -> bool:
    session = SessionLocal()
    try:
        record = PredictionRecord(
            text=text,
            prediction=prediction,
            confidence=confidence,
            raw_prediction=raw_prediction,
        )
        session.add(record)
        session.commit()
        return True
    except SQLAlchemyError as exc:
        logging.error("Failed to save prediction: %s", exc)
        session.rollback()
        return False
    finally:
        session.close()


def test_connection() -> str:
    session = SessionLocal()
    try:
        session.execute(text("SELECT 1"))
        return "connected"
    finally:
        session.close()
