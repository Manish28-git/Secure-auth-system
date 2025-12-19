from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime

from app.db.session import get_db
from app.db import models
from app.core.security import hash_password, verify_password, create_access_token, decode_token
from app.services.jwt_service import create_token_pair, rotate_refresh_token, is_refresh_valid, revoke_refresh
from app.core.events import log_event

router = APIRouter(prefix="/auth", tags=["auth"])

class SignupIn(BaseModel):
    email: str
    password: str

class LoginIn(BaseModel):
    email: str
    password: str

class RefreshIn(BaseModel):
    refresh_token: str

@router.post('/signup')
def signup(payload: SignupIn, db: Session = Depends(get_db)):
    email = payload.email.lower()
    existing = db.query(models.User).filter(models.User.email == email).first()
    if existing:
        raise HTTPException(status_code=400, detail='Email already registered')
    user = models.User(email=email, hashed_password=hash_password(payload.password))
    db.add(user); db.commit(); db.refresh(user)
    # create MFA row
    mfa = models.MFA(user_id=user.id)
    db.add(mfa); db.commit()
    # audit
    log_event(db, 'signup', user_id=user.id, metadata={'email': email})
    return {"id": user.id, "email": user.email}

@router.post('/login')
def login(payload: LoginIn, request: Request, db: Session = Depends(get_db)):
    email = payload.email.lower()
    user = db.query(models.User).filter(models.User.email == email).first()

    ip = request.client.host if request.client else None
    ua = request.headers.get('User-Agent')

    # Invalid email OR bad password
    if not user or not verify_password(payload.password, user.hashed_password):
        log_event(db, 'login_failed', user_id=(user.id if user else None), ip=ip, user_agent=ua)
        raise HTTPException(status_code=401, detail='Invalid credentials')

    

    device_id = request.headers.get("X-Device-Id", "unknown")
    ua = request.headers.get("User-Agent")
    ua_hash = hash(ua)

    mfa = (
    db.query(models.MFA)
    .filter(models.MFA.user_id == user.id)
    .first()
)

    # Check if device is trusted
    trusted_device = (
        db.query(models.TrustedDevice)
        .filter(models.TrustedDevice.user_id == user.id)
        .filter(models.TrustedDevice.device_id == device_id)
        .filter(models.TrustedDevice.user_agent_hash == str(ua_hash))
        .first()
    )

    if mfa and mfa.is_totp_enabled:
        if trusted_device:
            
            tokens = create_token_pair(db, user.id, device=device_id)
            log_event(db, "login_success_trusted_device", user_id=user.id, ip=ip, user_agent=ua)
            return tokens

        
        log_event(db, "mfa_challenge_new_device", user_id=user.id, ip=ip, user_agent=ua)
        return {
            "mfa_required": True,
            "user_id": user.id,
            "device_id": device_id
        }


    
    device = request.headers.get('X-Device-Id', 'unknown')
    tokens = create_token_pair(db, user.id, device=device)

    log_event(db, 'login_success', user_id=user.id, ip=ip, user_agent=ua)
    return tokens


@router.post('/token/refresh')
def refresh(payload: RefreshIn, db: Session = Depends(get_db)):
    try:
        data = decode_token(payload.refresh_token)
    except Exception:
        raise HTTPException(status_code=401, detail='Invalid refresh token')
    jti = data.get('jti')
    sub = data.get('sub')
    if not is_refresh_valid(db, jti):
        raise HTTPException(status_code=401, detail='Refresh token revoked or expired')
    new_pair = rotate_refresh_token(db, jti, sub)
    log_event(db, 'refresh_rotated', user_id=sub, metadata={'old_jti': jti})
    return new_pair

@router.post('/logout')
def logout(payload: RefreshIn, db: Session = Depends(get_db)):
    try:
        data = decode_token(payload.refresh_token)
    except Exception:
        raise HTTPException(status_code=400, detail='Invalid token')
    jti = data.get('jti')
    revoke_refresh(db, jti)
    log_event(db, 'logout', user_id=data.get('sub'))
    return {"ok": True}

from app.core.auth_dependencies import get_current_user

@router.get("/me")
def get_me(user = Depends(get_current_user)):
    return {
        "id": user.id,
        "email": user.email
    }
