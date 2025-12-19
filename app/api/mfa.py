from fastapi import APIRouter, HTTPException, Depends, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
import pyotp

from app.db import models
from app.db.session import get_db
from app.core.events import log_event
from app.core.security import create_token_pair, get_current_user
from app.utils.totp import (
    generate_totp_secret,
    encrypt_secret,
    decrypt_secret,
    generate_qr_code,
)

router = APIRouter(prefix="/mfa", tags=["mfa"])




class MFAVerifyIn(BaseModel):
    code: str


class VerifyLoginIn(BaseModel):
    user_id: str
    code: str
    device: str | None = None


# -----------------------------
# 1) ENROLL MFA (Generate QR + Secret)
# -----------------------------
@router.post("/enroll")
def enroll_mfa(
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    user = current_user

    # Generate TOTP secret
    secret = generate_totp_secret()
    encrypted_secret = encrypt_secret(secret)

    # Get or create MFA record
    mfa = db.query(models.MFA).filter_by(user_id=user.id).first()

    if not mfa:
        mfa = models.MFA(user_id=user.id)

    mfa.totp_secret_enc = encrypted_secret
    mfa.is_totp_enabled = False
    db.add(mfa)
    db.commit()

    # Generate OTP URI + QR
    otp_uri = pyotp.TOTP(secret).provisioning_uri(
        name=user.email,
        issuer_name="SecureAuthDemo"
    )

    qr_png_b64 = generate_qr_code(otp_uri)

    log_event(
        db,
        "mfa_enroll_started",
        user_id=user.id,
        ip=request.client.host
    )

    return {
        "secret": secret,
        "qr_code": qr_png_b64,
        "otp_uri": otp_uri
    }



@router.post("/verify")
def verify_mfa(
    payload: MFAVerifyIn,
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    user = current_user

    mfa = db.query(models.MFA).filter_by(user_id=user.id).first()
    if not mfa or not mfa.totp_secret_enc:
        raise HTTPException(status_code=400, detail="MFA not enrolled")

    secret = decrypt_secret(mfa.totp_secret_enc)
    totp = pyotp.TOTP(secret)

    print("USER ID:", user.id)
    print("ENCRYPTED SECRET IN DB:", mfa.totp_secret_enc)

    secret = decrypt_secret(mfa.totp_secret_enc)

    print("DECRYPTED SECRET:", secret)

    totp = pyotp.TOTP(secret)

    print("SERVER OTP NOW:", totp.now())
    print("USER OTP:", payload.code)


    if not totp.verify(str(payload.code), valid_window=1):
        log_event(db, "mfa_verify_failed", user_id=user.id)
        raise HTTPException(status_code=400, detail="Invalid OTP")

    mfa.is_totp_enabled = True
    db.commit()

    log_event(db, "mfa_verify_success", user_id=user.id)

    return {"ok": True, "message": "MFA enabled successfully"}



@router.post("/verify-login")
def verify_login_mfa(
    payload: VerifyLoginIn,
    request: Request,
    db: Session = Depends(get_db),
):
    user = db.query(models.User).get(payload.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    mfa = db.query(models.MFA).get(user.id)
    if not mfa or not mfa.is_totp_enabled:
        raise HTTPException(status_code=400, detail="MFA not enabled")

    secret = decrypt_secret(mfa.totp_secret_enc)
    totp = pyotp.TOTP(secret)

    if not totp.verify(payload.code, valid_window=1):
        log_event(db, "mfa_login_failed", user_id=user.id)
        raise HTTPException(status_code=400, detail="Invalid MFA code")

    # Trust device
    device_id = payload.device or request.headers.get("X-Device-Id", "unknown")
    ua = request.headers.get("User-Agent", "")
    ua_hash = hash(ua)

    trusted = models.TrustedDevice(
        user_id=user.id,
        device_id=device_id,
        user_agent_hash=str(ua_hash),
        ip=request.client.host
    )

    db.add(trusted)
    db.commit()

    log_event(
        db,
        "trusted_device_added",
        user_id=user.id,
        device=device_id
    )

    # Issue tokens
    tokens = create_token_pair(db, user.id, device=device_id)

    log_event(db, "mfa_login_success", user_id=user.id)

    return tokens

@router.get("/status")
def mfa_status(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    mfa = db.query(models.MFA).filter_by(user_id=current_user.id).first()

    return {
        "mfa_enabled": bool(mfa and mfa.is_totp_enabled)
    }

