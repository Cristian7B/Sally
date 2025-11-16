from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

from .database import engine, Base
from .models import User, Product, Rating
from .routes import users_router, products_router, ratings_router
from .routes.seed import router as seed_router

# Cargar variables de entorno
load_dotenv()

# Crear la aplicación FastAPI
app = FastAPI(
    title="MS Datos - Sistema de Recomendaciones",
    description="Microservicio de gestión de usuarios, productos y calificaciones",
    version="1.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especifica los orígenes permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registrar los routers
app.include_router(users_router)
app.include_router(products_router)
app.include_router(ratings_router)
app.include_router(seed_router)

# Crear las tablas en la base de datos al iniciar
Base.metadata.create_all(bind=engine)

@app.get("/")
async def root():
    """
    Endpoint raíz para verificar que el servicio está activo
    """
    return {
        "message": "MS Datos - Microservicio de Gestión de Datos",
        "status": "active",
        "version": "1.0.0",
        "endpoints": {
            "users": "/users",
            "products": "/products",
            "ratings": "/ratings",
            "docs": "/docs",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    """
    Endpoint de health check para verificar la conexión a la base de datos
    """
    from .database import SessionLocal
    from sqlalchemy import text
    
    try:
        db = SessionLocal()
        # Hacer una consulta simple para verificar la conexión
        db.execute(text("SELECT 1"))
        db.close()
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }

