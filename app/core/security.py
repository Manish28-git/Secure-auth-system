from datetime import datetime, timedelta
import uuid

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db import models
from app.core.config import settings



# AUTH SCHEMES

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")



# PASSWORD HASHING

def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)



# JWT CREATION

def create_access_token(user_id: str) -> str:
    exp = datetime.utcnow() + timedelta(seconds=settings.ACCESS_TOKEN_EXPIRES)
    payload = {
        "sub": user_id,
        "exp": exp,
        "type": "access",
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALG)


def create_refresh_token(
    db: Session,
    user_id: str,
    device: str = "unknown",
) -> str:
    jti = str(uuid.uuid4())         
    token_id = str(uuid.uuid4())    

    exp = datetime.utcnow() + timedelta(seconds=settings.REFRESH_TOKEN_EXPIRES)

    payload = {
        "sub": user_id,
        "jti": jti,
        "exp": exp,
        "type": "refresh",
    }

    token = jwt.encode(
        payload,
        settings.JWT_SECRET,
        algorithm=settings.JWT_ALG,
    )

    db_token = models.RefreshToken(
        id=token_id,
        jti=jti,
        user_id=user_id,
        expires_at=exp,
        device=device,
        is_revoked=False,
    )

    db.add(db_token)
    db.commit()

    return token



# CURRENT USER (JWT → USER)

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.JWT_ALG],
        )
        user_id: str | None = payload.get("sub")

        if user_id is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = db.query(models.User).get(user_id)
    if not user:
        raise credentials_exception

    return user




# TOKEN PAIR (MAIN HELPER)

def create_token_pair(
    db: Session,
    user_id: str,
    device: str = "unknown",
):
    access = create_access_token(user_id)
    refresh = create_refresh_token(db, user_id, device=device)

    return {
        "access_token": access,
        "refresh_token": refresh,
        "token_type": "bearer",
    }



# TOKEN UTILITIES

def decode_token(token: str):
    return jwt.decode(
        token,
        settings.JWT_SECRET,
        algorithms=[settings.JWT_ALG],
    )


def is_refresh_token_valid(db: Session, jti: str) -> bool:
    token = (
        db.query(models.RefreshToken)
        .filter(models.RefreshToken.jti == jti)
        .first()
    )
    return bool(
        token
        and not token.is_revoked
        and token.expires_at > datetime.utcnow()
    )


def revoke_refresh_token(db: Session, jti: str):
    token = (
        db.query(models.RefreshToken)
        .filter(models.RefreshToken.jti == jti)
        .first()
    )
    if token:
        token.is_revoked = True
        db.commit()
