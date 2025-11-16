from sqlalchemy import Column, BigInteger, Numeric, DateTime, ForeignKey, UniqueConstraint, Index, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base


class Rating(Base):
    """
    Modelo de calificación que representa la tabla 'ratings' en Supabase.
    Incluye la restricción única de user_id + product_id.
    """
    __tablename__ = "ratings"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(BigInteger, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    score = Column(Numeric(2, 1), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Restricciones
    __table_args__ = (
        UniqueConstraint('user_id', 'product_id', name='unique_user_product'),
        CheckConstraint('score >= 0 AND score <= 5', name='check_score_range'),
        Index('idx_ratings_user', 'user_id'),
        Index('idx_ratings_product', 'product_id'),
    )

    def __repr__(self):
        return f"<Rating(id={self.id}, user_id={self.user_id}, product_id={self.product_id}, score={self.score})>"
