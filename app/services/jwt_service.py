import uuid
from datetime import datetime, timedelta
from jose import jwt, JWTError
from app.core.config import settings
from app.db import models
from sqlalchemy.orm import Session

def create_token_pair(db: Session, user_id: str, device: str = None) -> dict:
    # access token
    access_payload = {"sub": user_id, "exp": datetime.utcnow() + timedelta(seconds=settings.ACCESS_TOKEN_EXPIRES)}
    access = jwt.encode(access_payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

    # refresh token with JTI
    jti = str(uuid.uuid4())
    refresh_payload = {"sub": user_id, "jti": jti, "exp": datetime.utcnow() + timedelta(seconds=settings.REFRESH_TOKEN_EXPIRES)}
    refresh = jwt.encode(refresh_payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)

    # persist refresh token record
    expires_at = datetime.utcnow() + timedelta(seconds=settings.REFRESH_TOKEN_EXPIRES)
    rt = models.RefreshToken(jti=jti, user_id=user_id, device=device, expires_at=expires_at)
    db.add(rt); db.commit()

    return {"access_token": access, "refresh_token": refresh, "token_type": "bearer"}

def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALG])
    except JWTError:
        raise

def rotate_refresh_token(db: Session, old_jti: str, user_id: str, device: str = None) -> dict:
    rec = db.query(models.RefreshToken).get(old_jti)
    if not rec or rec.revoked or rec.expires_at <= datetime.utcnow():
        raise Exception("Invalid or expired refresh token")
    rec.revoked = True
    db.add(rec); db.commit()
    return create_token_pair(db, user_id, device)

def is_refresh_valid(db: Session, jti: str) -> bool:
    rec = db.query(models.RefreshToken).get(jti)
    return bool(rec and not rec.revoked and rec.expires_at > datetime.utcnow())

def revoke_refresh(db: Session, jti: str):
    rec = db.query(models.RefreshToken).get(jti)
    if rec:
        rec.revoked = True
        db.add(rec); db.commit()
