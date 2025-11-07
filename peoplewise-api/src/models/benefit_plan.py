from sqlalchemy import Column, Integer, Text, UniqueConstraint
from sqlalchemy.orm import declarative_base



Base = declarative_base()

class BenefitPlan(Base):
    __tablename__ = "benefit_plan"

    plan_id = Column(Integer, primary_key=True, index=True)
    plan_name = Column(Text, nullable=False)
    category = Column(Text, nullable=False)

    __table_args__ = (
        UniqueConstraint("plan_name", name="uq_benefit_plan_name"),
    )
