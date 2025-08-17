import uuid
import datetime
from sqlalchemy import (
    Column, String, Text, Integer, Boolean, ForeignKey, DateTime, JSON
)
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(Text, unique=True, nullable=False)
    password_hash = Column(Text, nullable=False)
    display_name = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class UserRelationshipProfile(Base):
    __tablename__ = "user_relationship_profile"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"), unique=True)
    status = Column(Text)
    duration_bucket = Column(Text)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Couple(Base):
    __tablename__ = "couples"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    initiator_id = Column(String, ForeignKey("users.id"), nullable=False)
    partner_id = Column(String, ForeignKey("users.id"))
    partner_email = Column(Text)
    status = Column(Text, default="pending")
    invite_token = Column(String, unique=True)   # Add this line!
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
class CoupleMember(Base):
    __tablename__ = "couple_members"
    couple_id = Column(String, ForeignKey("couples.id"), primary_key=True)
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    role = Column(Text)

class Message(Base):
    __tablename__ = "messages"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    couple_id = Column(String, ForeignKey("couples.id"), nullable=False)
    sender_id = Column(String, ForeignKey("users.id"))
    kind = Column(Text, nullable=False)
    body = Column(Text)
    meta = Column(JSON)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class QuestionPack(Base):
    __tablename__ = "question_packs"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(Text, nullable=False)
    tier = Column(Text, nullable=False)
    description = Column(Text)
    is_active = Column(Boolean, default=True)

class Question(Base):
    __tablename__ = "questions"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    pack_id = Column(String, ForeignKey("question_packs.id"))
    text = Column(Text, nullable=False)
    mode = Column(Text, nullable=False)
    tone = Column(Text, nullable=False)
    tags = Column(Text)  # Use comma-separated string for SQLite
    status_target = Column(Text)  # Use comma-separated string for SQLite
    duration_target = Column(Text)  # Use comma-separated string for SQLite
    choices = Column(Text)  # Use comma-separated string for SQLite
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class GameSession(Base):
    __tablename__ = "game_sessions"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    couple_id = Column(String, ForeignKey("couples.id"), nullable=False)
    pack_id = Column(String, ForeignKey("question_packs.id"))
    total_questions = Column(Integer, nullable=False)
    status = Column(Text, default="active")
    started_at = Column(DateTime, default=datetime.datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)

class SessionQuestion(Base):
    __tablename__ = "session_questions"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_id = Column(String, ForeignKey("game_sessions.id"))
    question_id = Column(String, ForeignKey("questions.id"))
    sequence = Column(Integer, nullable=False)
    revealed = Column(Boolean, default=False)

class SessionAnswer(Base):
    __tablename__ = "session_answers"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    session_question_id = Column(String, ForeignKey("session_questions.id"))
    user_id = Column(String, ForeignKey("users.id"))
    answer_text = Column(Text)
    answer_choice = Column(Text)
    submitted_at = Column(DateTime, default=datetime.datetime.utcnow)

class Entitlement(Base):
    __tablename__ = "entitlements"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"))
    kind = Column(Text, nullable=False)
    provider = Column(Text)
    started_at = Column(DateTime, default=datetime.datetime.utcnow)
    expires_at = Column(DateTime)

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"))
    type = Column(Text)
    payload = Column(JSON)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


