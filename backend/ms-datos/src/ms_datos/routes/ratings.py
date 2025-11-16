from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List

from ..database import get_db
from ..models.rating import Rating
from ..models.user import User
from ..models.product import Product
from ..schemas.rating_schema import RatingCreate, RatingUpdate, RatingResponse, RatingWithDetails

router = APIRouter(
    prefix="/ratings",
    tags=["Ratings"]
)


@router.post("/", response_model=RatingResponse, status_code=status.HTTP_201_CREATED)
def create_rating(rating: RatingCreate, db: Session = Depends(get_db)):
    """
    Crear una nueva calificación.
    Un usuario solo puede calificar un producto una vez (constraint UNIQUE).
    """
    # Verificar que el usuario existe
    user = db.query(User).filter(User.id == rating.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {rating.user_id} no encontrado"
        )
    
    # Verificar que el producto existe
    product = db.query(Product).filter(Product.id == rating.product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {rating.product_id} no encontrado"
        )
    
    # Verificar si ya existe una calificación
    existing_rating = db.query(Rating).filter(
        Rating.user_id == rating.user_id,
        Rating.product_id == rating.product_id
    ).first()
    
    if existing_rating:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"El usuario {rating.user_id} ya calificó el producto {rating.product_id}. Use PUT para actualizar."
        )
    
    # Crear la calificación
    try:
        db_rating = Rating(**rating.model_dump())
        db.add(db_rating)
        db.commit()
        db.refresh(db_rating)
        return db_rating
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error de integridad al crear la calificación"
        )


@router.get("/", response_model=List[RatingResponse])
def get_ratings(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Obtener todas las calificaciones con paginación
    """
    ratings = db.query(Rating).offset(skip).limit(limit).all()
    return ratings


@router.get("/user/{user_id}", response_model=List[RatingResponse])
def get_ratings_by_user(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Obtener todas las calificaciones de un usuario específico
    """
    # Verificar que el usuario existe
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {user_id} no encontrado"
        )
    
    ratings = db.query(Rating).filter(
        Rating.user_id == user_id
    ).offset(skip).limit(limit).all()
    
    return ratings


@router.get("/user/{user_id}/with-details", response_model=List[RatingWithDetails])
def get_ratings_by_user_with_details(
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Obtener calificaciones de un usuario con detalles de productos
    """
    # Verificar que el usuario existe
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {user_id} no encontrado"
        )
    
    ratings = db.query(Rating, User.name, Product.name).join(
        User, Rating.user_id == User.id
    ).join(
        Product, Rating.product_id == Product.id
    ).filter(Rating.user_id == user_id).offset(skip).limit(limit).all()
    
    results = []
    for rating, user_name, product_name in ratings:
        rating_dict = {
            "id": rating.id,
            "user_id": rating.user_id,
            "product_id": rating.product_id,
            "score": rating.score,
            "created_at": rating.created_at,
            "user_name": user_name,
            "product_name": product_name
        }
        results.append(rating_dict)
    
    return results


@router.get("/product/{product_id}", response_model=List[RatingResponse])
def get_ratings_by_product(
    product_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Obtener todas las calificaciones de un producto específico
    """
    # Verificar que el producto existe
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {product_id} no encontrado"
        )
    
    ratings = db.query(Rating).filter(
        Rating.product_id == product_id
    ).offset(skip).limit(limit).all()
    
    return ratings


@router.get("/product/{product_id}/with-details", response_model=List[RatingWithDetails])
def get_ratings_by_product_with_details(
    product_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Obtener calificaciones de un producto con detalles de usuarios
    """
    # Verificar que el producto existe
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {product_id} no encontrado"
        )
    
    ratings = db.query(Rating, User.name, Product.name).join(
        User, Rating.user_id == User.id
    ).join(
        Product, Rating.product_id == Product.id
    ).filter(Rating.product_id == product_id).offset(skip).limit(limit).all()
    
    results = []
    for rating, user_name, product_name in ratings:
        rating_dict = {
            "id": rating.id,
            "user_id": rating.user_id,
            "product_id": rating.product_id,
            "score": rating.score,
            "created_at": rating.created_at,
            "user_name": user_name,
            "product_name": product_name
        }
        results.append(rating_dict)
    
    return results


@router.get("/{rating_id}", response_model=RatingResponse)
def get_rating(rating_id: int, db: Session = Depends(get_db)):
    """
    Obtener una calificación por ID
    """
    rating = db.query(Rating).filter(Rating.id == rating_id).first()
    if not rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Calificación con ID {rating_id} no encontrada"
        )
    return rating


@router.put("/user/{user_id}/product/{product_id}", response_model=RatingResponse)
def update_rating(
    user_id: int,
    product_id: int,
    rating_update: RatingUpdate,
    db: Session = Depends(get_db)
):
    """
    Actualizar una calificación existente basada en user_id y product_id
    """
    db_rating = db.query(Rating).filter(
        Rating.user_id == user_id,
        Rating.product_id == product_id
    ).first()
    
    if not db_rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe calificación del usuario {user_id} para el producto {product_id}"
        )
    
    # Actualizar el score
    db_rating.score = rating_update.score
    
    db.commit()
    db.refresh(db_rating)
    
    return db_rating


@router.delete("/{rating_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rating(rating_id: int, db: Session = Depends(get_db)):
    """
    Eliminar una calificación
    """
    db_rating = db.query(Rating).filter(Rating.id == rating_id).first()
    if not db_rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Calificación con ID {rating_id} no encontrada"
        )
    
    db.delete(db_rating)
    db.commit()
    
    return None


@router.delete("/user/{user_id}/product/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rating_by_user_product(
    user_id: int,
    product_id: int,
    db: Session = Depends(get_db)
):
    """
    Eliminar una calificación basada en user_id y product_id
    """
    db_rating = db.query(Rating).filter(
        Rating.user_id == user_id,
        Rating.product_id == product_id
    ).first()
    
    if not db_rating:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No existe calificación del usuario {user_id} para el producto {product_id}"
        )
    
    db.delete(db_rating)
    db.commit()
    
    return None
