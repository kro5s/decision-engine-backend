from uuid import UUID, uuid4

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PGUUID

from src.database import Base


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    user = relationship("User", back_populates="refresh_tokens")
    token_hash: Mapped[str] = mapped_column(String(255), unique=True)
    issued_at: Mapped[int] = mapped_column()
    expires_at: Mapped[int] = mapped_column()
    revoked_at: Mapped[int] = mapped_column(nullable=True)