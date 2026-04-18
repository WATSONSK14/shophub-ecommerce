from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, DateTime, ForeignKey, Boolean, Integer
from app.extensions import db
from datetime import datetime, timezone


class Token(db.Model):
    __tablename__ = "token"
    
    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id : Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    token : Mapped[str] = mapped_column(String(250), nullable=False)
    reason : Mapped[str] = mapped_column(String(250), nullable=False)
    is_active : Mapped[bool] = mapped_column(Boolean, default=True)
    created_at : Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))