from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """Schema base para usuario"""
    name: str = Field(..., min_length=1, max_length=200, description="Nombre del usuario")
    email: EmailStr = Field(..., description="Email del usuario")


class UserCreate(UserBase):
    """Schema para crear un usuario"""
    pass


class UserUpdate(BaseModel):
    """Schema para actualizar un usuario (todos los campos opcionales)"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    email: Optional[EmailStr] = None


class UserResponse(UserBase):
    """Schema de respuesta para usuario"""
    id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class UserWithStats(UserResponse):
    """Schema de usuario con estadísticas de calificaciones"""
    rating_count: int = 0
    average_rating_given: Optional[float] = None
