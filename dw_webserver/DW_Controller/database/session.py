from datetime import datetime

from sqlalchemy import BLOB, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from .base import Base

class Session(Base):
    """
    Data class for tracking active sessions connected to the webserver
    """

    __tablename__ = 'session'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(String(50))
    data: Mapped[str] = mapped_column(BLOB, nullable=True)
    start_time: Mapped[datetime] = mapped_column(DateTime)

    def __init__(self):
        super().__init__()

    def __repr__(self):
        return(
            f"Session("
            f"id={self.id!r},"        
            f"session_id={self.session_id!r},"
            f"data={self.data!r},"
            f"start_time={self.start_time!r}"
            f")"
            )