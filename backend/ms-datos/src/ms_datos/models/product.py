from sqlalchemy import Column, BigInteger, Text, Numeric, DateTime
from sqlalchemy.sql import func
from ..database import Base


class Product(Base):
    """
    Modelo de producto que representa la tabla 'products' en Supabase
    """
    __tablename__ = "products"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    name = Column(Text, nullable=False)
    category = Column(Text, nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Numeric(10, 2), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    def __repr__(self):
        return f"<Product(id={self.id}, name='{self.name}', category='{self.category}')>"
