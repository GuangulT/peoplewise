from __future__ import annotations

from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, TYPE_CHECKING

from src.db.base import Base

if TYPE_CHECKING:
    from src.models.department import Department

class Region(Base):
    __tablename__ = "region"

    region_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    region_name: Mapped[str] = mapped_column(String(50), nullable=False)

    # Relationships
    countries: Mapped[List["Country"]] = relationship("Country", back_populates="region")


class Country(Base):
    __tablename__ = "country"

    country_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    country_name: Mapped[str] = mapped_column(String(50), nullable=False)
    region_id: Mapped[int] = mapped_column(Integer, ForeignKey("region.region_id"), nullable=False)

    # Relationships
    region: Mapped["Region"] = relationship("Region", back_populates="countries")
    locations: Mapped[List["Location"]] = relationship("Location", back_populates="country")


class Location(Base):
    __tablename__ = "location"

    location_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    street_address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str] = mapped_column(String(100), nullable=False)
    state_province: Mapped[str | None] = mapped_column(String(100), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    country_id: Mapped[int] = mapped_column(Integer, ForeignKey("country.country_id"), nullable=False)

    # Relationships
    country: Mapped["Country"] = relationship("Country", back_populates="locations")
    departments: Mapped[List["Department"]] = relationship("Department", back_populates="location")
