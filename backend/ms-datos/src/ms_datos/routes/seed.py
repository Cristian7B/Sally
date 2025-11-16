from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.user import User
from ..models.product import Product
from ..models.rating import Rating
import random

router = APIRouter(prefix="/seed", tags=["seed"])

# Datos de ejemplo
SAMPLE_USERS = [
    {"name": "Juan Pérez", "email": "juan.perez@example.com"},
    {"name": "María García", "email": "maria.garcia@example.com"},
    {"name": "Carlos López", "email": "carlos.lopez@example.com"},
    {"name": "Ana Martínez", "email": "ana.martinez@example.com"},
    {"name": "Luis Rodríguez", "email": "luis.rodriguez@example.com"},
    {"name": "Laura Sánchez", "email": "laura.sanchez@example.com"},
    {"name": "Diego Torres", "email": "diego.torres@example.com"},
    {"name": "Sofía Ramírez", "email": "sofia.ramirez@example.com"},
    {"name": "Pedro Flores", "email": "pedro.flores@example.com"},
    {"name": "Carmen Díaz", "email": "carmen.diaz@example.com"},
]

SAMPLE_PRODUCTS = [
    {"name": "Laptop HP Pavilion", "category": "Electrónica", "description": "Laptop potente para trabajo y entretenimiento", "price": 899.99},
    {"name": "iPhone 15 Pro", "category": "Electrónica", "description": "Smartphone de última generación", "price": 1199.99},
    {"name": "Auriculares Sony WH-1000XM5", "category": "Electrónica", "description": "Auriculares con cancelación de ruido", "price": 349.99},
    {"name": "Teclado Mecánico Logitech", "category": "Electrónica", "description": "Teclado gaming RGB", "price": 129.99},
    {"name": "Monitor LG 27 pulgadas", "category": "Electrónica", "description": "Monitor 4K para productividad", "price": 449.99},
    
    {"name": "Camiseta Nike Deportiva", "category": "Ropa", "description": "Camiseta transpirable para deporte", "price": 34.99},
    {"name": "Jeans Levi's 501", "category": "Ropa", "description": "Jeans clásicos de mezclilla", "price": 79.99},
    {"name": "Zapatillas Adidas Ultraboost", "category": "Ropa", "description": "Zapatillas para running", "price": 159.99},
    {"name": "Chaqueta North Face", "category": "Ropa", "description": "Chaqueta impermeable para montaña", "price": 249.99},
    {"name": "Gorra New Era", "category": "Ropa", "description": "Gorra ajustable estilo urbano", "price": 29.99},
    
    {"name": "El Quijote de la Mancha", "category": "Libros", "description": "Clásico de la literatura española", "price": 19.99},
    {"name": "Cien Años de Soledad", "category": "Libros", "description": "Obra maestra de Gabriel García Márquez", "price": 24.99},
    {"name": "1984 - George Orwell", "category": "Libros", "description": "Novela distópica imprescindible", "price": 15.99},
    {"name": "El Código Da Vinci", "category": "Libros", "description": "Thriller de misterio", "price": 18.99},
    {"name": "Harry Potter - La Piedra Filosofal", "category": "Libros", "description": "Primer libro de la saga mágica", "price": 22.99},
    
    {"name": "Cafetera Nespresso", "category": "Hogar", "description": "Cafetera de cápsulas", "price": 179.99},
    {"name": "Aspiradora Dyson V11", "category": "Hogar", "description": "Aspiradora sin cable potente", "price": 549.99},
    {"name": "Juego de Sartenes Tefal", "category": "Hogar", "description": "Set de 3 sartenes antiadherentes", "price": 89.99},
    {"name": "Lámpara LED Philips Hue", "category": "Hogar", "description": "Bombilla inteligente RGB", "price": 49.99},
    {"name": "Edredón Nórdico King Size", "category": "Hogar", "description": "Edredón suave y cálido", "price": 119.99},
]


@router.post("/populate")
def populate_database(db: Session = Depends(get_db)):
    """
    Popula la base de datos con datos de ejemplo.
    Crea usuarios, productos y ratings aleatorios.
    """
    try:
        # Verificar si ya hay datos
        existing_users = db.query(User).count()
        existing_products = db.query(Product).count()
        
        if existing_users > 0 or existing_products > 0:
            return {
                "message": "La base de datos ya contiene datos. Usa /seed/reset para limpiar primero.",
                "users": existing_users,
                "products": existing_products
            }
        
        # Crear usuarios
        users = []
        for user_data in SAMPLE_USERS:
            user = User(**user_data)
            db.add(user)
            users.append(user)
        
        db.commit()
        
        # Refrescar usuarios para obtener IDs
        for user in users:
            db.refresh(user)
        
        # Crear productos
        products = []
        for product_data in SAMPLE_PRODUCTS:
            product = Product(**product_data)
            db.add(product)
            products.append(product)
        
        db.commit()
        
        # Refrescar productos para obtener IDs
        for product in products:
            db.refresh(product)
        
        # Crear ratings aleatorios (cada usuario califica entre 5-15 productos)
        ratings_created = 0
        for user in users:
            # Número aleatorio de productos que este usuario calificará
            num_ratings = random.randint(5, 15)
            # Seleccionar productos aleatorios
            rated_products = random.sample(products, min(num_ratings, len(products)))
            
            for product in rated_products:
                # Score aleatorio entre 1 y 5
                score = random.randint(1, 5)
                rating = Rating(
                    user_id=user.id,
                    product_id=product.id,
                    score=score
                )
                db.add(rating)
                ratings_created += 1
        
        db.commit()
        
        return {
            "message": "Base de datos poblada exitosamente",
            "users_created": len(users),
            "products_created": len(products),
            "ratings_created": ratings_created
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error al poblar la base de datos: {str(e)}")


@router.delete("/reset")
def reset_database(db: Session = Depends(get_db)):
    """
    Elimina todos los datos de la base de datos.
    ¡CUIDADO! Esta operación no se puede deshacer.
    """
    try:
        # Eliminar en orden correcto (ratings primero por foreign keys)
        ratings_deleted = db.query(Rating).delete()
        products_deleted = db.query(Product).delete()
        users_deleted = db.query(User).delete()
        
        db.commit()
        
        return {
            "message": "Base de datos limpiada exitosamente",
            "ratings_deleted": ratings_deleted,
            "products_deleted": products_deleted,
            "users_deleted": users_deleted
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error al limpiar la base de datos: {str(e)}")


@router.get("/stats")
def get_database_stats(db: Session = Depends(get_db)):
    """
    Obtiene estadísticas de la base de datos.
    """
    users_count = db.query(User).count()
    products_count = db.query(Product).count()
    ratings_count = db.query(Rating).count()
    
    # Calcular promedio de ratings por usuario
    avg_ratings_per_user = ratings_count / users_count if users_count > 0 else 0
    
    return {
        "users": users_count,
        "products": products_count,
        "ratings": ratings_count,
        "avg_ratings_per_user": round(avg_ratings_per_user, 2)
    }
