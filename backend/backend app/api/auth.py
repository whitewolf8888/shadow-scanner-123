from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from app.models.database import get_db, User
from app.core.security import FortressGuard, create_access_token, get_password_hash, verify_password
from config import get_settings

router = APIRouter(prefix="/auth", tags=["Authentication"])

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

@router.post("/register")
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    # Check if exists
    db_user = db.query(User).filter(User.email == user_data.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    hashed_pw = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        hashed_password=hashed_pw,
        tier="free",
        scans_limit=10
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create token
    settings = get_settings()
    token = create_access_token({"user_id": new_user.id}, settings.JWT_SECRET)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": new_user.id,
            "email": new_user.email,
            "tier": new_user.tier
        }
    }

@router.post("/login")
def login(user_data: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_data.email).first()
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    settings = get_settings()
    token = create_access_token({"user_id": user.id}, settings.JWT_SECRET)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "tier": user.tier,
            "scans_remaining": user.scans_limit - user.scans_used_today
        }
    }