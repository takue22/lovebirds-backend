from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from app.models import User
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///lovebirds_dev.db")
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@example.com")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

router = APIRouter()

class AdminLoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/login")
def admin_login(data: AdminLoginRequest):
    # Only admin email can login here
    if data.email != ADMIN_EMAIL:
        raise HTTPException(status_code=403, detail="Not an admin account")
    db = SessionLocal()
    admin_user = db.query(User).filter(User.email == data.email).first()
    db.close()
    if not admin_user:
        raise HTTPException(status_code=404, detail="Admin user not found")
    return {"msg": "Admin login success", "user_id": admin_user.id}

@router.get("/users")
def list_users():
    db = SessionLocal()
    users = db.query(User).all()
    db.close()
    return [
        {"id": u.id, "email": u.email, "display_name": u.display_name, "created_at": u.created_at}
        for u in users
    ]