from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

class Session(Base):
    """
    Data class for tracking active sessions connected to the webserver
    """

    __tablename__ = 'session'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(String(50))
    role_id: Mapped[int] = mapped_column(Integer, ForeignKey("role.role_id"))
    start_time: Mapped[datetime] = mapped_column(DateTime)
    connection_id: Mapped[str] = mapped_column(String(50))
    page: Mapped[str] = mapped_column(String(50), nullable=True)

    role: Mapped["Role"] = relationship(
        back_populates="sessions"
    )

    def __init__(self):
        super().__init__()

    def __repr__(self):
        return(
            f"Session(\n"
            f"id={self.id!r},\n"
            f"session_id={self.session_id!r},\n"
            f"role_id={self.role_id!r},\n"
            f"start_time={self.start_time!r},\n"
            f"connection_id={self.connection_id!r},\n"
            f"page={self.page!r},\n"
            f")"
            )