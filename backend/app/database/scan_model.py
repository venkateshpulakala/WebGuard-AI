from sqlalchemy import Column, String, DateTime, JSON, Text
from datetime import datetime, timezone

from app.database.database import Base


class ScanHistory(Base):

    __tablename__ = "scan_history"

    scan_id = Column(String(36), primary_key=True)
    url = Column(String(2048), nullable=False)
    status = Column(String(20), nullable=False)

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc)
    )

    completed_at = Column(DateTime, nullable=True)

    report = Column(JSON, nullable=True)

    error = Column(Text, nullable=True)