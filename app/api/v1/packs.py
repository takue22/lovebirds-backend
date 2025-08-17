from fastapi import APIRouter, HTTPException
from app.models import QuestionPack, Question
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///lovebirds_dev.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

router = APIRouter()

@router.get("/")
def list_packs():
    db = SessionLocal()
    try:
        packs = db.query(QuestionPack).filter(QuestionPack.is_active == True).all()
        return [
            {
                "id": p.id,
                "name": p.name,
                "tier": p.tier,
                "description": p.description,
                "is_active": p.is_active
            }
            for p in packs
        ]
    finally:
        db.close()

@router.get("/{pack_id}/questions")
def get_pack_questions(pack_id: str):
    db = SessionLocal()
    try:
        questions = db.query(Question).filter(Question.pack_id == pack_id).all()
        return [
            {
                "id": q.id,
                "text": q.text,
                "mode": q.mode,
                "tone": q.tone,
                "tags": q.tags,
                "status_target": q.status_target,
                "duration_target": q.duration_target,
                "choices": q.choices
            }
            for q in questions
        ]
    finally:
        db.close()