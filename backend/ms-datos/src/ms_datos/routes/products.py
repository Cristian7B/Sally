from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional

from ..database import get_db
from ..models.product import Product
from ..models.rating import Rating
from ..schemas.product_schema import ProductCreate, ProductUpdate, ProductResponse, ProductWithRating

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


@router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    """
    Crear un nuevo producto
    """
    db_product = Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    
    return db_product


@router.get("/", response_model=List[ProductResponse])
def get_products(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Obtener lista de productos con paginación y filtro por categoría
    """
    query = db.query(Product)
    
    # Filtrar por categoría si se proporciona
    if category:
        query = query.filter(Product.category == category)
    
    products = query.offset(skip).limit(limit).all()
    return products


@router.get("/with-ratings", response_model=List[ProductWithRating])
def get_products_with_ratings(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    min_rating: Optional[float] = Query(None, ge=0, le=5, description="Calificación mínima"),
    db: Session = Depends(get_db)
):
    """
    Obtener productos con su calificación promedio y cantidad de ratings
    """
    query = db.query(
        Product,
        func.avg(Rating.score).label('average_rating'),
        func.count(Rating.id).label('rating_count')
    ).outerjoin(Rating, Product.id == Rating.product_id).group_by(Product.id)
    
    # Filtrar por categoría
    if category:
        query = query.filter(Product.category == category)
    
    # Filtrar por rating mínimo
    if min_rating is not None:
        query = query.having(func.avg(Rating.score) >= min_rating)
    
    results = query.offset(skip).limit(limit).all()
    
    # Construir respuesta
    products_with_ratings = []
    for product, avg_rating, rating_count in results:
        product_dict = {
            "id": product.id,
            "name": product.name,
            "category": product.category,
            "description": product.description,
            "price": product.price,
            "created_at": product.created_at,
            "average_rating": float(avg_rating) if avg_rating else None,
            "rating_count": rating_count or 0
        }
        products_with_ratings.append(product_dict)
    
    return products_with_ratings


@router.get("/categories", response_model=List[str])
def get_categories(db: Session = Depends(get_db)):
    """
    Obtener lista de categorías únicas
    """
    categories = db.query(Product.category).distinct().filter(Product.category.isnot(None)).all()
    return [cat[0] for cat in categories]


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """
    Obtener un producto por ID
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {product_id} no encontrado"
        )
    return product


@router.get("/{product_id}/with-rating", response_model=ProductWithRating)
def get_product_with_rating(product_id: int, db: Session = Depends(get_db)):
    """
    Obtener un producto con su calificación promedio
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {product_id} no encontrado"
        )
    
    # Calcular estadísticas de rating
    stats = db.query(
        func.avg(Rating.score).label('average_rating'),
        func.count(Rating.id).label('rating_count')
    ).filter(Rating.product_id == product_id).first()
    
    product_dict = {
        "id": product.id,
        "name": product.name,
        "category": product.category,
        "description": product.description,
        "price": product.price,
        "created_at": product.created_at,
        "average_rating": float(stats.average_rating) if stats.average_rating else None,
        "rating_count": stats.rating_count or 0
    }
    
    return product_dict


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_update: ProductUpdate,
    db: Session = Depends(get_db)
):
    """
    Actualizar un producto existente
    """
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {product_id} no encontrado"
        )
    
    # Actualizar solo los campos proporcionados
    update_data = product_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_product, field, value)
    
    db.commit()
    db.refresh(db_product)
    
    return db_product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """
    Eliminar un producto (también eliminará sus calificaciones por CASCADE)
    """
    db_product = db.query(Product).filter(Product.id == product_id).first()
    if not db_product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Producto con ID {product_id} no encontrado"
        )
    
    db.delete(db_product)
    db.commit()
    
    return None
