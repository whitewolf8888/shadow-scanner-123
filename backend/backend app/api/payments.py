from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from app.models.database import get_db, User
from app.services.stripe_service import StripeService
from app.core.security import security
from jose import jwt
from config import get_settings

router = APIRouter(prefix="/payments", tags=["Payments"])

def get_current_user_id(token: str = Depends(security), db: Session = Depends(get_db)):
    settings = get_settings()
    payload = jwt.decode(token.credentials, settings.JWT_SECRET, algorithms=["HS256"])
    user = db.query(User).filter(User.id == payload["user_id"]).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

@router.post("/create-checkout-session")
async def create_checkout(
    tier: str,  # "pro" or "enterprise"
    current_user: User = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """
    Stripe checkout link generate karna - User yahan se $49 ya $199 pay karega
    """
    if tier not in ["pro", "enterprise"]:
        raise HTTPException(status_code=400, detail="Invalid tier. Choose 'pro' or 'enterprise'")
    
    settings = get_settings()
    stripe_service = StripeService(
        settings.STRIPE_SECRET_KEY,
        settings.STRIPE_WEBHOOK_SECRET,
        settings.STRIPE_PRICE_PRO,
        settings.STRIPE_PRICE_ENTERPRISE
    )
    
    # Create Stripe customer if not exists
    if not current_user.stripe_customer_id:
        customer_id = stripe_service.create_customer(current_user.email)
        current_user.stripe_customer_id = customer_id
        db.commit()
    
    # Create checkout URL
    checkout_url = stripe_service.create_checkout_session(
        current_user.stripe_customer_id,
        tier,
        current_user.id
    )
    
    return {
        "checkout_url": checkout_url,
        "tier": tier,
        "price": "$49/month" if tier == "pro" else "$199/month"
    }

@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Stripe yahan payment updates bhejta hai - AUTOMATED MONEY HANDLING
    """
    settings = get_settings()
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature")
    
    stripe_service = StripeService(
        settings.STRIPE_SECRET_KEY,
        settings.STRIPE_WEBHOOK_SECRET,
        settings.STRIPE_PRICE_PRO,
        settings.STRIPE_PRICE_ENTERPRISE
    )
    
    try:
        result = stripe_service.handle_webhook(payload, sig_header, db)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/subscription-status")
async def subscription_status(current_user: User = Depends(get_current_user_id)):
    """User ko batana ki uska kitna usage bacha hai"""
    return {
        "tier": current_user.tier,
        "status": current_user.status,
        "scans_used_today": current_user.scans_used_today,
        "scans_limit": current_user.scans_limit,
        "scans_remaining": current_user.scans_limit - current_user.scans_used_today,
        "current_period_end": current_user.current_period_end
    }