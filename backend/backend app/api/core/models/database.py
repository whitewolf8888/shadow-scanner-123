from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Enum, JSON, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from datetime import datetime
import enum

Base = declarative_base()

class SubscriptionTier(str, enum.Enum):
    FREE = "free"
    PRO = "pro"          # $49/month
    ENTERPRISE = "enterprise"  # $199/month

class SubscriptionStatus(str, enum.Enum):
    ACTIVE = "active"
    CANCELED = "canceled"
    PAST_DUE = "past_due"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    
    # Stripe integration (For $$)
    stripe_customer_id = Column(String, nullable=True)
    stripe_subscription_id = Column(String, nullable=True)
    tier = Column(Enum(SubscriptionTier), default=SubscriptionTier.FREE)
    status = Column(Enum(SubscriptionStatus), default=SubscriptionStatus.ACTIVE)
    
    # Usage tracking (For limiting free users)
    scans_used_today = Column(Integer, default=0)
    scans_limit = Column(Integer, default=10)  # Free = 10/day
    api_calls_used = Column(Integer, default=0)
    api_calls_limit = Column(Integer, default=0)
    
    last_reset_date = Column(DateTime, default=datetime.utcnow)
    current_period_end = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    scans = relationship("ScanHistory", back_populates="user")
    
    def check_and_reset_usage(self):
        """Reset daily counters at midnight"""
        now = datetime.utcnow()
        if now.date() > self.last_reset_date.date():
            self.scans_used_today = 0
            self.api_calls_used = 0
            self.last_reset_date = now

class ScanHistory(Base):
    __tablename__ = "scan_history"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    target = Column(String, index=True)
    target_type = Column(String)  # ip or domain
    shadow_score = Column(Integer)  # 0-1000
    risk_level = Column(String)     # CRITICAL/HIGH/MEDIUM/LOW
    ai_report = Column(JSON)        # AI analysis results
    raw_data = Column(JSON, nullable=True)  # Raw Shodan/etc data
    diff_from_previous = Column(JSON, nullable=True)  # Changes detected
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", back_populates="scans")

def get_db():
    from config import get_settings
    settings = get_settings()
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    from config import get_settings
    settings = get_settings()
    engine = create_engine(settings.DATABASE_URL)
    Base.metadata.create_all(bind=engine)