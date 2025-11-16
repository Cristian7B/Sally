import uvicorn
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

def main():
    """
    Punto de entrada principal para ejecutar el microservicio ms_recomendacion
    """
    host = os.getenv("API_HOST", "localhost")
    port = int(os.getenv("API_PORT", "8001"))
    
    uvicorn.run(
        "src.ms_recomendacion.main:app",
        host=host,
        port=port,
        reload=True  # Habilitar reload automático en desarrollo
    )


if __name__ == "__main__":
    main()

