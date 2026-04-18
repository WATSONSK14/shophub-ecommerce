from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Text
from app.extensions import db
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from .product import Product


class Category(db.Model):
    __tablename__ = "category"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    slug: Mapped[str] = mapped_column(String(200), nullable=False, unique=True)
    description: Mapped[str|None] = mapped_column(Text, nullable=True)
    image_url: Mapped[str|None] = mapped_column(String(300), nullable=True)

    products: Mapped[list["Product"]] = relationship("Product", back_populates="category")