from sqlalchemy import Column, BigInteger, Text, DateTime
from sqlalchemy.sql import func
from ..database import Base


class User(Base):
    """
    Modelo de usuario que representa la tabla 'users' en Supabase
    """
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
    name = Column(Text, nullable=False)
    email = Column(Text, nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}', email='{self.email}')>"
