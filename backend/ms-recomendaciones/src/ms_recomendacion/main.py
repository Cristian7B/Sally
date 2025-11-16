from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import logging

from .routes import recommendations_router
from .ms_datos_client import get_ms_datos_client

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()

# Crear la aplicación FastAPI
app = FastAPI(
    title="MS Recomendaciones - Sistema de Recomendaciones",
    description="Microservicio de generación de recomendaciones personalizadas usando Collaborative Filtering",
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

# Registrar routers
app.include_router(recommendations_router)


@app.get("/")
async def root():
    """
    Endpoint raíz para verificar que el servicio está activo
    """
    return {
        "message": "MS Recomendaciones - Microservicio de Recomendaciones",
        "status": "active",
        "version": "1.0.0",
        "algorithm": "Collaborative Filtering (Cosine Similarity)",
        "endpoints": {
            "recommendations": "/recommendations/{user_id}",
            "user_stats": "/recommendations/{user_id}/stats",
            "docs": "/docs",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """
    Endpoint de health check para verificar el estado del microservicio
    y la conexión con ms_datos
    """
    ms_datos = get_ms_datos_client()
    
    # Verificar conexión con ms_datos
    ms_datos_health = ms_datos.health_check()
    
    ms_datos_status = ms_datos_health.get("status") == "healthy"
    
    overall_status = "healthy" if ms_datos_status else "degraded"
    
    return {
        "status": overall_status,
        "services": {
            "ms_datos": {
                "status": "connected" if ms_datos_status else "disconnected",
                "url": os.getenv("MS_DATOS_URL", "http://localhost:8000"),
                "details": ms_datos_health
            }
        }
    }


@app.on_event("startup")
async def startup_event():
    """Evento al iniciar la aplicación"""
    logger.info("🚀 Iniciando MS Recomendaciones...")
    logger.info(f"📍 MS Datos URL: {os.getenv('MS_DATOS_URL', 'http://localhost:8000')}")
    
    # Verificar conexión con ms_datos
    ms_datos = get_ms_datos_client()
    health = ms_datos.health_check()
    
    if health.get("status") == "healthy":
        logger.info("✅ Conexión exitosa con MS Datos")
    else:
        logger.warning(f"⚠️  No se pudo conectar con MS Datos: {health.get('error', 'Unknown error')}")


@app.on_event("shutdown")
async def shutdown_event():
    """Evento al cerrar la aplicación"""
    logger.info("🛑 Cerrando MS Recomendaciones...")
    
    # Cerrar cliente HTTP
    ms_datos = get_ms_datos_client()
    ms_datos.close()
    
    logger.info("👋 MS Recomendaciones cerrado correctamente")