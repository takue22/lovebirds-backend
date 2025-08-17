from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from app.models import Message, Couple, User
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import os, uuid, datetime

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///lovebirds_dev.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

router = APIRouter()

class SendMessageRequest(BaseModel):
    couple_id: str
    sender_id: str  # null for system/game messages
    kind: str  # 'text', 'system', 'game'
    body: str = None
    meta: dict = None

@router.post("/")
def send_message(data: SendMessageRequest):
    db = SessionLocal()
    try:
        # Validate couple exists
        couple = db.query(Couple).filter(Couple.id == data.couple_id).first()
        if not couple:
            raise HTTPException(status_code=404, detail="Couple not found")
        # Validate sender (for non-system messages)
        if data.sender_id is not None:
            user = db.query(User).filter(User.id == data.sender_id).first()
            if not user:
                raise HTTPException(status_code=404, detail="Sender not found")
        msg = Message(
            id=str(uuid.uuid4()),
            couple_id=data.couple_id,
            sender_id=data.sender_id,
            kind=data.kind,
            body=data.body,
            meta=data.meta,
            created_at=datetime.datetime.utcnow()
        )
        db.add(msg)
        db.commit()
        db.refresh(msg)
        return {
            "msg_id": msg.id,
            "created_at": msg.created_at,
            "kind": msg.kind,
            "body": msg.body,
            "meta": msg.meta,
            "sender_id": msg.sender_id
        }
    except Exception as e:
        db.rollback()
        print("Send message error:", e)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.get("/")
def get_messages(couple_id: str = Query(...)):
    """
    Get all messages for a couple, newest first
    """
    db = SessionLocal()
    try:
        msgs = db.query(Message).filter(Message.couple_id == couple_id).order_by(Message.created_at.desc()).all()
        return [
            {
                "msg_id": m.id,
                "created_at": m.created_at,
                "kind": m.kind,
                "body": m.body,
                "meta": m.meta,
                "sender_id": m.sender_id
            }
            for m in msgs
        ]
    finally:
        db.close()