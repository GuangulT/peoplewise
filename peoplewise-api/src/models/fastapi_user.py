from __future__ import annotations

from typing import Optional, TYPE_CHECKING
from fastapi_users_db_sqlalchemy import SQLAlchemyBaseUserTableUUID
from sqlalchemy import Integer, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from src.db.base import Base

if TYPE_CHECKING:
    # Only used for type hints; not imported at runtime → prevents circular imports
    from src.models.user import Role
    from src.models.employee import Employee
    from src.models.department import Department  # if you have a Department model

class FastAPIUser(SQLAlchemyBaseUserTableUUID, Base):
    __tablename__ = "fastapi_users"

    # App-specific fields
    role_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("role.role_id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    employee_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("employee.employee_id", ondelete="SET NULL"),
        nullable=True,
        unique=True,   # one user ↔ one employee
        index=True,
    )

    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    department_id: Mapped[Optional[int]] = mapped_column(
        Integer,
        ForeignKey("department.department_id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Relationships (string targets avoid import cycles)
    role: Mapped[Optional["Role"]] = relationship(
        "Role", back_populates="fastapi_users"
    )

    employee: Mapped[Optional["Employee"]] = relationship(
        "Employee", back_populates="fastapi_user", passive_deletes=True
    )

    __table_args__ = (
        # name the unique constraint so migrations are stable
        UniqueConstraint("employee_id", name="uq_fastapi_users_employee_id"),
    )

    def __repr__(self) -> str:
        return f"<FastAPIUser id={self.id} email={getattr(self, 'email', None)!r} employee_id={self.employee_id}>"
