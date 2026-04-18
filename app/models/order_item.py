from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, Float, ForeignKey
from app.extensions import db
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .order import Order


class OrderItem(db.Model):
    __tablename__ = "orderitem"

    id : Mapped[int] = mapped_column(Integer, primary_key=True)
    order_id : Mapped[int] = mapped_column(ForeignKey("order.id"), nullable=False)
    product_id : Mapped[int] = mapped_column(ForeignKey("product.id"), nullable=False)
    product_name : Mapped[str] = mapped_column(String(250), nullable=False)
    product_quantity : Mapped[int] = mapped_column(Integer, nullable=False)
    product_price : Mapped[float] = mapped_column(Float, nullable=False)
    total_price : Mapped[float] = mapped_column(Float, nullable=False)

    order : Mapped["Order"] = relationship("Order", back_populates="order_items")
