import requests
import os
from dotenv import load_dotenv
from typing import List, Optional, Dict, Any
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()

MS_DATOS_URL = os.getenv("MS_DATOS_URL", "http://localhost:8000")


class MSDatosClient:
    """
    Cliente HTTP para comunicarse con el microservicio ms_datos
    """
    
    def __init__(self, base_url: str = MS_DATOS_URL):
        """
        Inicializar el cliente
        
        Args:
            base_url: URL base del microservicio ms_datos
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def health_check(self) -> Dict[str, Any]:
        """
        Verificar el estado del microservicio ms_datos
        
        Returns:
            Dict con información del estado
        """
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error al verificar health de ms_datos: {e}")
            return {"status": "unhealthy", "error": str(e)}
    
    # ============ ENDPOINTS DE USUARIOS ============
    
    def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """
        Obtener información de un usuario
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Dict con datos del usuario o None si no existe
        """
        try:
            response = self.session.get(f"{self.base_url}/users/{user_id}", timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"Usuario {user_id} no encontrado")
                return None
            logger.error(f"Error HTTP al obtener usuario {user_id}: {e}")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Error al obtener usuario {user_id}: {e}")
            return None
    
    def get_users(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Obtener lista de usuarios
        
        Args:
            skip: Offset para paginación
            limit: Límite de resultados
            
        Returns:
            Lista de usuarios
        """
        try:
            response = self.session.get(
                f"{self.base_url}/users",
                params={"skip": skip, "limit": limit},
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error al obtener usuarios: {e}")
            return []
    
    # ============ ENDPOINTS DE PRODUCTOS ============
    
    def get_product(self, product_id: int) -> Optional[Dict[str, Any]]:
        """
        Obtener información de un producto
        
        Args:
            product_id: ID del producto
            
        Returns:
            Dict con datos del producto o None si no existe
        """
        try:
            response = self.session.get(f"{self.base_url}/products/{product_id}", timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"Producto {product_id} no encontrado")
                return None
            logger.error(f"Error HTTP al obtener producto {product_id}: {e}")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Error al obtener producto {product_id}: {e}")
            return None
    
    def get_products(self, skip: int = 0, limit: int = 1000, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Obtener lista de productos
        
        Args:
            skip: Offset para paginación
            limit: Límite de resultados
            category: Filtrar por categoría (opcional)
            
        Returns:
            Lista de productos
        """
        try:
            params = {"skip": skip, "limit": limit}
            if category:
                params["category"] = category
            
            response = self.session.get(
                f"{self.base_url}/products",
                params=params,
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error al obtener productos: {e}")
            return []
    
    def get_products_with_ratings(self, skip: int = 0, limit: int = 1000) -> List[Dict[str, Any]]:
        """
        Obtener productos con sus calificaciones promedio
        
        Args:
            skip: Offset para paginación
            limit: Límite de resultados
            
        Returns:
            Lista de productos con ratings
        """
        try:
            response = self.session.get(
                f"{self.base_url}/products/with-ratings",
                params={"skip": skip, "limit": limit},
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error al obtener productos con ratings: {e}")
            return []
    
    # ============ ENDPOINTS DE RATINGS ============
    
    def get_ratings_by_user(self, user_id: int, skip: int = 0, limit: int = 1000) -> List[Dict[str, Any]]:
        """
        Obtener todas las calificaciones de un usuario
        
        Args:
            user_id: ID del usuario
            skip: Offset para paginación
            limit: Límite de resultados
            
        Returns:
            Lista de calificaciones del usuario
        """
        try:
            response = self.session.get(
                f"{self.base_url}/ratings/user/{user_id}",
                params={"skip": skip, "limit": limit},
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error al obtener ratings del usuario {user_id}: {e}")
            return []
    
    def get_ratings_by_product(self, product_id: int, skip: int = 0, limit: int = 1000) -> List[Dict[str, Any]]:
        """
        Obtener todas las calificaciones de un producto
        
        Args:
            product_id: ID del producto
            skip: Offset para paginación
            limit: Límite de resultados
            
        Returns:
            Lista de calificaciones del producto
        """
        try:
            response = self.session.get(
                f"{self.base_url}/ratings/product/{product_id}",
                params={"skip": skip, "limit": limit},
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error al obtener ratings del producto {product_id}: {e}")
            return []
    
    def get_all_ratings(self, skip: int = 0, limit: int = 10000) -> List[Dict[str, Any]]:
        """
        Obtener todas las calificaciones del sistema
        
        Args:
            skip: Offset para paginación
            limit: Límite de resultados
            
        Returns:
            Lista de todas las calificaciones
        """
        try:
            response = self.session.get(
                f"{self.base_url}/ratings",
                params={"skip": skip, "limit": limit},
                timeout=15
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Error al obtener todos los ratings: {e}")
            return []
    
    def close(self):
        """Cerrar la sesión HTTP"""
        self.session.close()


# Instancia global del cliente
ms_datos_client = MSDatosClient()


def get_ms_datos_client() -> MSDatosClient:
    """
    Dependencia para obtener el cliente de ms_datos
    """
    return ms_datos_client
