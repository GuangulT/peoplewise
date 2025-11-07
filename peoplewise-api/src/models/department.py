from sqlalchemy import Integer, String, ForeignKey, Text
from sqlalchemy.orm import relationship, Mapped, mapped_column
from src.db.base import Base
from typing import List, Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from src.models.employee import Employee
    from src.models.location import Location
    from src.models.performance import PayGrade


class Department(Base):
    __tablename__ = "department"

    department_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    dept_name: Mapped[str] = mapped_column(String(50), nullable=False)
    parent_dept_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("department.department_id"), nullable=True
    )
    location_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("location.location_id"), nullable=False
    )

    # Relationships
    parent = relationship(
        "Department",
        remote_side=[department_id],
        back_populates="children",
        foreign_keys=[parent_dept_id],
    )
    children: Mapped[List["Department"]] = relationship(
        "Department",
        back_populates="parent",
        cascade="all, delete-orphan",
        foreign_keys=[parent_dept_id],
    )
    location: Mapped["Location"] = relationship("Location", back_populates="departments")
    employees: Mapped[List["Employee"]] = relationship("Employee", back_populates="department")


