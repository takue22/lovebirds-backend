from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.models import GameSession, QuestionPack, Question, SessionQuestion, SessionAnswer, Couple, User
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import os, uuid, datetime, random

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///lovebirds_dev.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

router = APIRouter()

class StartGameRequest(BaseModel):
    couple_id: str
    pack_id: str
    total_questions: int

@router.post("/start")
def start_game(data: StartGameRequest):
    db = SessionLocal()
    try:
        # Validate couple and pack
        couple = db.query(Couple).filter(Couple.id == data.couple_id).first()
        pack = db.query(QuestionPack).filter(QuestionPack.id == data.pack_id).first()
        if not couple or not pack:
            raise HTTPException(status_code=404, detail="Couple or pack not found")
        # Pick random questions from pack
        questions = db.query(Question).filter(Question.pack_id == pack.id).all()
        if len(questions) < data.total_questions:
            raise HTTPException(status_code=400, detail="Not enough questions in pack")
        selected = random.sample(questions, data.total_questions)
        # Create game session
        session_obj = GameSession(
            id=str(uuid.uuid4()),
            couple_id=couple.id,
            pack_id=pack.id,
            total_questions=data.total_questions,
            status="active",
            started_at=datetime.datetime.utcnow()
        )
        db.add(session_obj)
        db.commit()
        # Link questions to session
        for idx, q in enumerate(selected):
            sq = SessionQuestion(
                id=str(uuid.uuid4()),
                session_id=session_obj.id,
                question_id=q.id,
                sequence=idx + 1,
                revealed=False
            )
            db.add(sq)
        db.commit()
        db.refresh(session_obj)
        return {"session_id": session_obj.id, "question_count": data.total_questions}
    except Exception as e:
        db.rollback()
        print("Start game error:", e)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

class AnswerRequest(BaseModel):
    session_question_id: str
    user_id: str
    answer_text: str = None
    answer_choice: str = None

@router.post("/{session_id}/answer")
def submit_answer(session_id: str, data: AnswerRequest):
    db = SessionLocal()
    try:
        # Validate session and question
        session_obj = db.query(GameSession).filter(GameSession.id == session_id).first()
        session_question = db.query(SessionQuestion).filter(SessionQuestion.id == data.session_question_id, SessionQuestion.session_id == session_id).first()
        if not session_obj or not session_question:
            raise HTTPException(status_code=404, detail="Session or question not found")
        # Validate user
        user = db.query(User).filter(User.id == data.user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        # Store answer
        answer = SessionAnswer(
            id=str(uuid.uuid4()),
            session_question_id=data.session_question_id,
            user_id=data.user_id,
            answer_text=data.answer_text,
            answer_choice=data.answer_choice,
            submitted_at=datetime.datetime.utcnow()
        )
        db.add(answer)
        db.commit()
        db.refresh(answer)
        return {"answer_id": answer.id}
    except Exception as e:
        db.rollback()
        print("Submit answer error:", e)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.post("/{session_id}/reveal")
def reveal_question(session_id: str, session_question_id: str):
    db = SessionLocal()
    try:
        session_question = db.query(SessionQuestion).filter(SessionQuestion.id == session_question_id, SessionQuestion.session_id == session_id).first()
        if not session_question:
            raise HTTPException(status_code=404, detail="Session question not found")
        # Get answers
        answers = db.query(SessionAnswer).filter(SessionAnswer.session_question_id == session_question_id).all()
        session_question.revealed = True
        db.commit()
        return {
            "revealed": True,
            "answers": [
                {
                    "user_id": a.user_id,
                    "answer_text": a.answer_text,
                    "answer_choice": a.answer_choice
                }
                for a in answers
            ]
        }
    except Exception as e:
        db.rollback()
        print("Reveal error:", e)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.get("/{session_id}")
def get_session(session_id: str):
    db = SessionLocal()
    try:
        session_obj = db.query(GameSession).filter(GameSession.id == session_id).first()
        questions = db.query(SessionQuestion).filter(SessionQuestion.session_id == session_id).order_by(SessionQuestion.sequence.asc()).all()
        return {
            "session": {
                "id": session_obj.id,
                "couple_id": session_obj.couple_id,
                "pack_id": session_obj.pack_id,
                "total_questions": session_obj.total_questions,
                "status": session_obj.status,
                "started_at": session_obj.started_at,
                "ended_at": session_obj.ended_at,
            },
            "questions": [
                {
                    "id": q.id,
                    "question_id": q.question_id,
                    "sequence": q.sequence,
                    "revealed": q.revealed
                }
                for q in questions
            ]
        }
    finally:
        db.close()