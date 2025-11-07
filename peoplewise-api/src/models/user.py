# src/models/user.py
from __future__ import annotations
from typing import TYPE_CHECKING, Optional, List

from sqlalchemy import Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.db.base import Base

if TYPE_CHECKING:
    from src.models.fastapi_user import FastAPIUser  # UUID PK user table

class Role(Base):
    __tablename__ = "role"
    __table_args__ = (
        UniqueConstraint("role_name", name="uq_role_role_name"),
    )

    role_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    role_name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    description: Mapped[Optional[str]] = mapped_column(Text)

    # FastAPIUser model must define: role_id = mapped_column(ForeignKey("role.role_id"), nullable=True)
    # and: role = relationship("Role", back_populates="fastapi_users")
    fastapi_users: Mapped[List["FastAPIUser"]] = relationship(
        "FastAPIUser",
        back_populates="role",
        cascade="save-update",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return f"<Role id={self.role_id} name={self.role_name!r}>"

class Tenant(Base):
    __tablename__ = "tenants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)

    def __repr__(self) -> str:
        return f"<Tenant id={self.id} name={self.name!r}>"
