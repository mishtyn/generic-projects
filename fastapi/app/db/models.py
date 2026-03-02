from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    func,
)


class TimestampMixin:
    """Mixin with created_at and updated_at timestamp fields."""

    created_at = Column(DateTime, server_default=func.now(), default=datetime.utcnow)
    updated_at = Column(DateTime, onupdate=func.now())
