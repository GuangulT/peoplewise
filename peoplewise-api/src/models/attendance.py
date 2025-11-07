from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, text, TIMESTAMP, Integer, Text
from src.db.base import Base  # or wherever your Base is

class Attendance(Base):
    __tablename__ = "attendance"

    attendance_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id"), index=True)
    check_in_at: Mapped[str] = mapped_column(TIMESTAMP(timezone=True), nullable=False)
    check_out_at: Mapped[str | None] = mapped_column(TIMESTAMP(timezone=True))
    status: Mapped[str | None] = mapped_column(Text)  # change to Enum if you applied it
    notes: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[str] = mapped_column(TIMESTAMP(timezone=True), server_default=text("now()"))

    employee = relationship("Employee", backref="attendance_records")
