import uuid
from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey, Integer
from sqlalchemy import func
from sqlalchemy.orm import relationship
from app.db.base import Base

def gen_uuid():
    return str(uuid.uuid4())

class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=gen_uuid)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    mfa = relationship("MFA", uselist=False, back_populates="user")
    refresh_tokens = relationship("RefreshToken", back_populates="user")

class MFA(Base):
    __tablename__ = "mfas"
    user_id = Column(String, ForeignKey("users.id"), primary_key=True)
    totp_secret_enc = Column(String, nullable=True)
    is_totp_enabled = Column(Boolean, default=False)
    backup_codes_hash = Column(Text, nullable=True)
    user = relationship("User", back_populates="mfa")

class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()), autoincrement=False)
    jti = Column(String, unique=True, index=True, nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    device = Column(String, nullable=False)
    expires_at = Column(DateTime, nullable=False)
    is_revoked = Column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="refresh_tokens")

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, nullable=True)
    event_type = Column(String, nullable=False)
    ip = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    # Use a different Python attribute name to avoid conflict with SQLAlchemy's .metadata
    # but keep the actual DB column name as "metadata" (optional).
    metadata_json = Column("metadata", Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class TrustedDevice(Base):
    __tablename__ = "trusted_devices"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)

    device_id = Column(String, nullable=False)         # generated fingerprint
    user_agent_hash = Column(String, nullable=False)   # hashed User-Agent
    ip = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")
