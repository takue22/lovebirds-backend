from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import uuid

router = APIRouter()

class CheckoutRequest(BaseModel):
    couple_id: str
    amount: int  # USD cents
    currency: str = "USD"

@router.post("/checkout")
def checkout(data: CheckoutRequest):
    # For dev, just simulate Stripe session
    fake_session_id = str(uuid.uuid4())
    return {
        "checkout_url": f"https://checkout.stripe.dev/session/{fake_session_id}",
        "amount": data.amount,
        "currency": data.currency,
        "status": "pending"
    }