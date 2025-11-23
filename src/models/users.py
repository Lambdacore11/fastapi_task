from sqlalchemy import Boolean, Integer, LargeBinary, String
from sqlalchemy.orm import mapped_column

from .base import Base


class User(Base):
    __tablename__ = "users"

    id = mapped_column(Integer, primary_key=True)
    username = mapped_column(
        String(50),
        nullable=False,
        index=True,
        unique=True,
    )
    password = mapped_column(LargeBinary, nullable=False)
    is_active = mapped_column(Boolean, default=True, nullable=False)
    is_admin = mapped_column(Boolean, default=False, nullable=False)
