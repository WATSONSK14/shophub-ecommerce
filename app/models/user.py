from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer, Boolean, DateTime
from flask_login import UserMixin
from app.extensions import db
from datetime import datetime

class User(db.Model, UserMixin):
    __tablename__ = "user"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(100), nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    last_email_send: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_admin : Mapped[bool] = mapped_column(Boolean, default=False)

