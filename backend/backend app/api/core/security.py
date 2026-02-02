import re
import ipaddress
import hashlib
import secrets
from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt
from typing import Optional

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class FortressGuard:
    """
    Security Layer - Agar yeh hack hua toh business band
    """
    DOMAIN_REGEX = re.compile(
        r'^(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,}$'
    )
    # Dangerous characters that could be used for command injection
    DANGEROUS_CHARS = re.compile(r'[;|&$`\{\}\[\]\\<>!#\(\)*?]')
    
    @staticmethod
    def validate_target(target: str) -> dict:
        """
        Returns: {'valid': bool, 'type': 'ip|domain', 'canonical': str, 'hash': str}
        """
        if not target or len(target) > 253 or len(target) < 3:
            return {"valid": False, "error": "Invalid length (3-253 chars)"}
        
        target = target.strip().lower()
        
        # Block command injection attempts
        if FortressGuard.DANGEROUS_CHARS.search(target):
            return {"valid": False, "error": "Malicious characters detected. Input sanitized."}
        
        # Check if it's an IP
        try:
            ip = ipaddress.ip_address(target)
            # Block private IPs (security measure)
            if ip.is_private or ip.is_reserved or ip.is_loopback or ip.is_multicast:
                return {"valid": False, "error": "Private/Reserved IP addresses not allowed"}
            return {
                "valid": True, 
                "type": "ip", 
                "canonical": str(ip),
                "hash": hashlib.sha256(str(ip).encode()).hexdigest()[:16]
            }
        except ValueError:
            pass
        
        # Check if it's a domain
        if FortressGuard.DOMAIN_REGEX.match(target):
            # Prevent subdomain enumeration attacks (limit depth)
            if target.count('.') > 10:
                return {"valid": False, "error": "Subdomain depth exceeded"}
            return {
                "valid": True,
                "type": "domain",
                "canonical": target,
                "hash": hashlib.sha256(target.encode()).hexdigest()[:16]
            }
        
        return {"valid": False, "error": "Invalid format. Use IP (1.2.3.4) or Domain (example.com)"}
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)
    
    @staticmethod
    def create_access_token(data: dict, secret: str, expires_delta: Optional[timedelta] = None):
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(days=7)  # 7 days default
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, secret, algorithm="HS256")
    
    @staticmethod
    def generate_api_key():
        """Generate secure random API key for enterprise users"""
        return secrets.token_urlsafe(32)