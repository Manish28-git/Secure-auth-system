import json
from sqlalchemy.orm import Session
from app.db import models

def log_event(
    db: Session,
    event_type: str,
    user_id: str = None,
    ip: str = None,
    user_agent: str = None,
    metadata: dict = None,
    device=None,
):
    """
    Writes an audit log entry into audit_logs table.
    metadata dict is stored as JSON string.
    """

    record = models.AuditLog(
        user_id=user_id,
        event_type=event_type,
        ip=ip,
        user_agent=user_agent,
        metadata_json=json.dumps(metadata or {})
    )

    db.add(record)
    db.commit()

