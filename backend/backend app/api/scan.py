from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import os
import requests

from app.core.security import FortressGuard, security
from app.models.database import get_db, User, ScanHistory
from app.services.ai_analyzer import ShadowAI
from jose import jwt
from config import get_settings

router = APIRouter(prefix="/scan", tags=["Scanning"])
ai_engine = ShadowAI()

def get_current_user(token: str = Depends(security), db: Session = Depends(get_db)):
    """JWT verify karke current user nikalo"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        settings = get_settings()
        payload = jwt.decode(token.credentials, settings.JWT_SECRET, algorithms=["HS256"])
        user_id: int = payload.get("user_id")
        if user_id is None:
            raise credentials_exception
    except:
        raise credentials_exception
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    
    # Daily reset check
    user.check_and_reset_usage()
    db.commit()
    
    return user

class ScanRequest(BaseModel):
    target: str
    include_raw: bool = False

async def perform_recon(target: str, target_type: str, api_key: str):
    """
    Actual reconnaissance - Shodan, etc.
    Abhi ke liye dummy data, baad mein real APIs connect karna
    """
    result = {
        "target": target,
        "type": target_type,
        "timestamp": __import__('datetime').datetime.utcnow().isoformat(),
        "ports": [80, 443],  # Default
        "technologies": ["nginx", "cloudflare"],
        "shodan": None
    }
    
    # Shodan API call (if key available)
    if api_key:
        try:
            import shodan
            api = shodan.Shodan(api_key)
            if target_type == "ip":
                host = api.host(target)
                result["ports"] = host.get('ports', [80, 443])
                result["technologies"] = [item.get('product') for item in host.get('data', []) if item.get('product')]
                result["shodan"] = {"os": host.get('os'), "org": host.get('org')}
        except:
            pass  # Fail silently, use defaults
    
    return result

@router.post("/")
async def create_scan(
    request: ScanRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Main endpoint - Yeh tumhari earning ka main source hai
    """
    settings = get_settings()
    
    # 1. Check subscription limits (FREE user ko rokna)
    if current_user.scans_used_today >= current_user.scans_limit:
        raise HTTPException(
            status_code=429,
            detail={
                "message": f"Daily limit reached ({current_user.scans_limit} scans)",
                "upgrade_url": "/pricing",
                "current_tier": current_user.tier,
                "suggested_action": "Upgrade to Pro for 100 scans/day"
            }
        )
    
    # 2. Validate target (Security)
    validation = FortressGuard.validate_target(request.target)
    if not validation['valid']:
        raise HTTPException(status_code=400, detail=validation['error'])
    
    target = validation['canonical']
    target_type = validation['type']
    
    # 3. Check previous scan for diff (Pro feature)
    previous_scan = db.query(ScanHistory).filter(
        ScanHistory.user_id == current_user.id,
        ScanHistory.target == target
    ).order_by(ScanHistory.created_at.desc()).first()
    
    # 4. Perform reconnaissance
    recon_data = await perform_recon(target, target_type, settings.SHODAN_API_KEY)
    
    # 5. AI Analysis (Paid feature)
    ai_result = ai_engine.analyze_recon(recon_data, target)
    
    # 6. Diff checking (If previous exists)
    diff_data = None
    if previous_scan and previous_scan.ai_report:
        diff_data = ai_engine.compare_scans(
            {
                "shadow_score": ai_result.get('shadow_score'),
                "ports": recon_data["ports"],
                "technologies": recon_data["technologies"],
                "date": "current"
            },
            {
                "shadow_score": previous_scan.shadow_score,
                "ports": previous_scan.ai_report.get('ports', []),
                "technologies": previous_scan.ai_report.get('technologies', []),
                "date": str(previous_scan.created_at)
            }
        )
    
    # 7. Save to database
    new_scan = ScanHistory(
        user_id=current_user.id,
        target=target,
        target_type=target_type,
        shadow_score=ai_result.get('shadow_score', 500),
        risk_level=ai_result.get('risk_level', 'MEDIUM'),
        ai_report=ai_result,
        raw_data=recon_data if request.include_raw else None,
        diff_from_previous=diff_data
    )
    db.add(new_scan)
    
    # 8. Update usage
    current_user.scans_used_today += 1
    db.commit()
    db.refresh(new_scan)
    
    # 9. Return response
    return {
        "scan_id": new_scan.id,
        "target": target,
        "scan_date": new_scan.created_at,
        "shadow_score": ai_result.get('shadow_score'),
        "risk_level": ai_result.get('risk_level'),
        "executive_summary": ai_result.get('executive_summary'),
        "key_findings": ai_result.get('key_findings'),
        "recommendations": ai_result.get('recommendations'),
        "diff_alert": diff_data,  # Pro feature
        "business_impact": ai_result.get('business_impact'),
        "usage": {
            "used": current_user.scans_used_today,
            "limit": current_user.scans_limit,
            "remaining": current_user.scans_limit - current_user.scans_used_today
        }
    }

@router.get("/history")
async def get_scan_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 10
):
    """User ka history - Free users ke liye last 7 days, Pro ke liye unlimited"""
    scans = db.query(ScanHistory).filter(
        ScanHistory.user_id == current_user.id
    ).order_by(ScanHistory.created_at.desc()).limit(limit).all()
    
    return {
        "scans": [
            {
                "id": s.id,
                "target": s.target,
                "score": s.shadow_score,
                "risk": s.risk_level,
                "date": s.created_at,
                "has_changes": s.diff_from_previous is not None
            } for s in scans
        ],
        "total_available": len(scans)
    }