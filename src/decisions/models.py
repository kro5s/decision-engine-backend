import enum
from uuid import UUID, uuid4

from sqlalchemy import String, Enum, Integer, CheckConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PGUUID

from src.database import Base


class DecisionType(enum.Enum):
    finance = "finance"
    career = "career"
    education = "education"
    health = "health"
    social = "social"
    family = "family"
    home = "home"
    ethic = "ethic"
    life_strategy = "life_strategy"
    risk_oriented = "risk_oriented"
    temporary = "temporary"


class DecisionStatus(enum.Enum):
    opened = "opened"
    closed = "closed"
    paused = "paused"


class Decision(Base):
    __tablename__ = "decisions"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String(1024), nullable=True)
    type: Mapped[DecisionType] = mapped_column(
        Enum(DecisionType, name="decision_type"),
        nullable=True
    )
    status: Mapped[DecisionStatus] = mapped_column(
        Enum(DecisionStatus, name="decision_status"),
        default=DecisionStatus.opened,
        nullable=False
    )

    user_id = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )

    option_list = relationship("Option", back_populates="decision", cascade="all, delete-orphan")


class Option(Base):
    __tablename__ = "options"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String(1024), nullable=True)

    decision_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("decisions.id", ondelete="CASCADE"),
        nullable=False
    )
    decision = relationship("Decision", back_populates="option_list")

    criteria_list = relationship("Criteria", back_populates="option", cascade="all, delete-orphan")


class Criteria(Base):
    __tablename__ = "criteria"
    __table_args__ = (
        CheckConstraint("weight >= 1 AND weight <= 10", name="ck_criteria_weight"),
    )

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(String(1024), nullable=True)
    weight: Mapped[int] = mapped_column(Integer, nullable=False)

    option_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("options.id", ondelete="CASCADE"),
        nullable=False
    )
    option = relationship("Option", back_populates="criteria_list")