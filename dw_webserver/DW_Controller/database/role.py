from datetime import datetime
from typing import List

from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

class Role(Base):
    """
    Data class for tracking roles and associated privileges
    """

    __tablename__ = 'role'
    role_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50))

    #Privileges:
    control: Mapped[bool] = mapped_column(Boolean)

    sessions: Mapped[List["Session"]] = relationship(
        back_populates="role", cascade='all'
    )

    def __init__(self):
        super().__init__()

    def __repr__(self):
        return(
            f"Role("
            f"role_id={self.role_id!r},\n"
            f"name={self.name!r},\n"
            f"control={self.control!r},\n"
            f")"
            )
    
    def __init__(self, name: str, control=False):
        self.name = name
        self.control = control

