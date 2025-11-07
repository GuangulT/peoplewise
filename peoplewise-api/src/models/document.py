from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    func,
    Enum as SAEnum,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import datetime
from typing import Optional

from src.db.base import Base, TimestampMixin
from sqlalchemy.orm import relationship

class Document(Base, TimestampMixin):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("employee.employee_id"), nullable=False, index=True
    )

    document_type: Mapped[str] = mapped_column(
        String, nullable=False, index=True
    )  # e.g., "contract", "certification"
    file_name: Mapped[str] = mapped_column(String, nullable=False)
    file_path: Mapped[str] = mapped_column(
        String, nullable=False
    )  # This would be the S3 key
    file_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # In bytes
    mime_type: Mapped[Optional[str]] = mapped_column(
        String, nullable=True
    )  # e.g., "application/pdf"

    # Relationship to Employee (many documents to one employee)
    employee = relationship("Employee", back_populates="documents")
    ai_screening_results = relationship(
        "AIScreeningResult",
        back_populates="resume_document",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Document(id={self.id}, name='{self.file_name}', employee_id={self.employee_id})>"
