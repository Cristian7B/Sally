from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime
from decimal import Decimal


class ProductBase(BaseModel):
    """Schema base para producto"""
    name: str = Field(..., min_length=1, max_length=500, description="Nombre del producto")
    category: Optional[str] = Field(None, max_length=200, description="Categoría del producto")
    description: Optional[str] = Field(None, description="Descripción del producto")
    price: Optional[Decimal] = Field(None, ge=0, description="Precio del producto")


class ProductCreate(ProductBase):
    """Schema para crear un producto"""
    pass


class ProductUpdate(BaseModel):
    """Schema para actualizar un producto (todos los campos opcionales)"""
    name: Optional[str] = Field(None, min_length=1, max_length=500)
    category: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    price: Optional[Decimal] = Field(None, ge=0)


class ProductResponse(ProductBase):
    """Schema de respuesta para producto"""
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ProductWithRating(ProductResponse):
    """Schema de producto con calificación promedio"""
    average_rating: Optional[float] = None
    rating_count: int = 0