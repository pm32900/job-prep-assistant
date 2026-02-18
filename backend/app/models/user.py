from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
 
    # Relationships
    prep_plans: Mapped[list["PrepPlan"]] = relationship("PrepPlan", back_populates="user", cascade="all, delete-orphan")
    practice_attempts: Mapped[list["PracticeAttempt"]] = relationship("PracticeAttempt", back_populates="user", cascade="all, delete-orphan")
 
    def __repr__(self) -> str:
        return f"<User id={self.id} email={self.email}>"