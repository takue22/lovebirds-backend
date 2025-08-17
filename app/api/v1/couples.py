# from fastapi import APIRouter, HTTPException, Depends
# from pydantic import BaseModel, EmailStr
# from app.models import Couple, User
# from sqlalchemy.orm import sessionmaker
# from sqlalchemy import create_engine
# import uuid, os, datetime

# DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///lovebirds_dev.db")
# engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# router = APIRouter()

# class CreateCoupleRequest(BaseModel):
#     partner_name: str
#     partner_email: EmailStr = None

# class AcceptInviteRequest(BaseModel):
#     invite_token: str
#     partner_user_id: str  # The user joining

# def generate_invite_token():
#     return str(uuid.uuid4())

# @router.post("/")
# def create_couple(data: CreateCoupleRequest, user_id: str):
#     """
#     Create a couple and generate an invite token.
#     """
#     db = SessionLocal()
#     try:
#         # Find initiator user
#         initiator = db.query(User).filter(User.id == user_id).first()
#         if not initiator:
#             raise HTTPException(status_code=404, detail="User not found")
#         # Create couple with pending status
#         couple = Couple(
#             id=str(uuid.uuid4()),
#             initiator_id=initiator.id,
#             partner_email=data.partner_email,
#             status="pending",
#             invite_token=generate_invite_token(),
#             created_at=datetime.datetime.utcnow()
#         )
#         db.add(couple)
#         db.commit()
#         db.refresh(couple)
#         invite_url = f"http://localhost:8000/api/v1/couples/accept?token={couple.invite_token}"
#         return {
#             "couple_id": couple.id,
#             "invite_token": couple.invite_token,
#             "invite_url": invite_url
#         }
#     except Exception as e:
#         db.rollback()
#         print("Create couple error:", e)
#         raise HTTPException(status_code=500, detail=str(e))
#     finally:
#         db.close()

# @router.post("/accept")
# def accept_invite(data: AcceptInviteRequest):
#     """
#     Partner uses invite token to join couple.
#     """
#     db = SessionLocal()
#     try:
#         couple = db.query(Couple).filter(Couple.invite_token == data.invite_token, Couple.status == "pending").first()
#         if not couple:
#             raise HTTPException(status_code=404, detail="Invalid or expired invite token")
#         # Set partner_id and confirm couple
#         couple.partner_id = data.partner_user_id
#         couple.status = "confirmed"
#         db.commit()
#         return {"msg": "Couple confirmed", "couple_id": couple.id}
#     except Exception as e:
#         db.rollback()
#         print("Accept invite error:", e)
#         raise HTTPException(status_code=500, detail=str(e))
#     finally:
#         db.close()

# @router.get("/{id}")
# def get_couple(id: str):
#     db = SessionLocal()
#     couple = db.query(Couple).filter(Couple.id == id).first()
#     db.close()
#     if not couple:
#         raise HTTPException(status_code=404, detail="Couple not found")
#     return {
#         "id": couple.id,
#         "initiator_id": couple.initiator_id,
#         "partner_id": couple.partner_id,
#         "status": couple.status,
#         "invite_token": couple.invite_token
#     }

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from app.models import Couple, User
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
import uuid, os, datetime
from app.utils.emailer import send_email_stub  # Import the email stub

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///lovebirds_dev.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

router = APIRouter()

class CreateCoupleRequest(BaseModel):
    partner_name: str
    partner_email: EmailStr = None

class AcceptInviteRequest(BaseModel):
    invite_token: str
    partner_user_id: str  # The user joining

def generate_invite_token():
    return str(uuid.uuid4())

@router.post("/")
def create_couple(data: CreateCoupleRequest, user_id: str):
    """
    Create a couple and generate an invite token.
    """
    db = SessionLocal()
    try:
        # Find initiator user
        initiator = db.query(User).filter(User.id == user_id).first()
        if not initiator:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Create couple with pending status
        couple = Couple(
            id=str(uuid.uuid4()),
            initiator_id=initiator.id,
            partner_email=data.partner_email,
            status="pending",
            invite_token=generate_invite_token(),
            created_at=datetime.datetime.utcnow()
        )
        db.add(couple)
        db.commit()
        db.refresh(couple)

        invite_url = f"http://localhost:8000/api/v1/couples/accept?token={couple.invite_token}"

        # Send email if partner_email exists
        if data.partner_email:
            send_email_stub(
                data.partner_email,
                "LoveBirds Invite",
                f"Your partner invited you! Join here: {invite_url}"
            )

        return {
            "couple_id": couple.id,
            "invite_token": couple.invite_token,
            "invite_url": invite_url
        }
    except Exception as e:
        db.rollback()
        print("Create couple error:", e)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.post("/accept")
def accept_invite(data: AcceptInviteRequest):
    """
    Partner uses invite token to join couple.
    """
    db = SessionLocal()
    try:
        couple = db.query(Couple).filter(
            Couple.invite_token == data.invite_token,
            Couple.status == "pending"
        ).first()
        if not couple:
            raise HTTPException(status_code=404, detail="Invalid or expired invite token")

        # Set partner_id and confirm couple
        couple.partner_id = data.partner_user_id
        couple.status = "confirmed"
        db.commit()
        return {"msg": "Couple confirmed", "couple_id": couple.id}
    except Exception as e:
        db.rollback()
        print("Accept invite error:", e)
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()

@router.get("/{id}")
def get_couple(id: str):
    db = SessionLocal()
    couple = db.query(Couple).filter(Couple.id == id).first()
    db.close()
    if not couple:
        raise HTTPException(status_code=404, detail="Couple not found")
    return {
        "id": couple.id,
        "initiator_id": couple.initiator_id,
        "partner_id": couple.partner_id,
        "status": couple.status,
        "invite_token": couple.invite_token
    }
