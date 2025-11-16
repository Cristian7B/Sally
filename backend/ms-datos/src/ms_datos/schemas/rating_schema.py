from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from decimal import Decimal


class RatingBase(BaseModel):
    """Schema base para calificación"""
    user_id: int = Field(..., gt=0, description="ID del usuario")
    product_id: int = Field(..., gt=0, description="ID del producto")
    score: Decimal = Field(..., ge=0, le=5, description="Calificación de 0 a 5")


class RatingCreate(RatingBase):
    """Schema para crear una calificación"""
    pass


class RatingUpdate(BaseModel):
    """Schema para actualizar una calificación"""
    score: Decimal = Field(..., ge=0, le=5, description="Nueva calificación de 0 a 5")


class RatingResponse(RatingBase):
    """Schema de respuesta para calificación"""
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class RatingWithDetails(RatingResponse):
    """Schema de calificación con detalles de usuario y producto"""
    user_name: Optional[str] = None
    product_name: Optional[str] = None