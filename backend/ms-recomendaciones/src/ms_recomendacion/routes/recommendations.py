from fastapi import APIRouter, HTTPException, status, Query
from typing import List, Dict, Any
import logging

from ..ms_datos_client import get_ms_datos_client, MSDatosClient
from ..algoritmo import get_recommendation_engine, RecommendationEngine

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"]
)


@router.get("/{user_id}", response_model=List[Dict[str, Any]])
async def get_recommendations(
    user_id: int,
    top_n: int = Query(10, ge=1, le=50, description="Número de recomendaciones a generar"),
    min_similarity: float = Query(0.1, ge=0.0, le=1.0, description="Similitud mínima entre usuarios")
):
    """
    Obtener recomendaciones personalizadas para un usuario.
    
    El algoritmo usa Collaborative Filtering basado en similitud de coseno:
    1. Verifica que el usuario exista
    2. Obtiene todas las calificaciones del usuario
    3. Encuentra usuarios similares basándose en sus calificaciones
    4. Predice scores para productos no calificados por el usuario
    5. Retorna los top N productos recomendados
    
    Si el usuario no tiene calificaciones, retorna productos mejor calificados globalmente.
    
    Args:
        user_id: ID del usuario para generar recomendaciones
        top_n: Número máximo de recomendaciones (1-50)
        min_similarity: Similitud mínima para considerar usuarios similares (0.0-1.0)
    
    Returns:
        Lista de productos recomendados con score predicho
    """
    logger.info(f"📊 Generando recomendaciones para usuario {user_id} (top_n={top_n})")
    
    # Obtener clientes
    ms_datos = get_ms_datos_client()
    engine = get_recommendation_engine()
    
    # 1. Verificar que el usuario existe
    logger.info(f"🔍 Verificando existencia del usuario {user_id}")
    user = ms_datos.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {user_id} no encontrado"
        )
    
    logger.info(f"✅ Usuario encontrado: {user.get('name', 'Unknown')}")
    
    # 2. Obtener calificaciones del usuario
    logger.info(f"📥 Obteniendo calificaciones del usuario {user_id}")
    user_ratings = ms_datos.get_ratings_by_user(user_id)
    logger.info(f"📊 Usuario tiene {len(user_ratings)} calificaciones")
    
    # 3. Obtener todas las calificaciones del sistema (para encontrar usuarios similares)
    logger.info(f"📥 Obteniendo todas las calificaciones del sistema")
    all_ratings = ms_datos.get_all_ratings()
    logger.info(f"📊 Total de calificaciones en el sistema: {len(all_ratings)}")
    
    if not all_ratings:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No hay suficientes datos para generar recomendaciones"
        )
    
    # 4. Obtener todos los productos
    logger.info(f"📥 Obteniendo catálogo de productos")
    all_products = ms_datos.get_products()
    logger.info(f"📊 Total de productos disponibles: {len(all_products)}")
    
    if not all_products:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="No hay productos disponibles para recomendar"
        )
    
    # 5. Generar recomendaciones
    try:
        recommendations = engine.generate_recommendations(
            user_id=user_id,
            all_ratings=all_ratings,
            user_ratings=user_ratings,
            all_products=all_products,
            top_n=top_n,
            min_similarity=min_similarity
        )
        
        logger.info(f"✅ Generadas {len(recommendations)} recomendaciones para usuario {user_id}")
        
        if not recommendations:
            return {
                "message": "No se pudieron generar recomendaciones para este usuario",
                "user_id": user_id,
                "recommendations": []
            }
        
        return recommendations
        
    except Exception as e:
        logger.error(f"❌ Error al generar recomendaciones: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al generar recomendaciones: {str(e)}"
        )


@router.get("/{user_id}/stats")
async def get_user_recommendation_stats(user_id: int):
    """
    Obtener estadísticas del usuario para el sistema de recomendaciones
    
    Args:
        user_id: ID del usuario
    
    Returns:
        Estadísticas del usuario: ratings count, promedio, categorías favoritas, etc.
    """
    logger.info(f"📊 Obteniendo estadísticas de recomendación para usuario {user_id}")
    
    ms_datos = get_ms_datos_client()
    
    # Verificar usuario
    user = ms_datos.get_user(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {user_id} no encontrado"
        )
    
    # Obtener ratings del usuario
    user_ratings = ms_datos.get_ratings_by_user(user_id)
    
    if not user_ratings:
        return {
            "user_id": user_id,
            "user_name": user.get('name'),
            "total_ratings": 0,
            "average_rating": None,
            "favorite_categories": [],
            "rated_products": []
        }
    
    # Calcular estadísticas
    total_ratings = len(user_ratings)
    total_score = sum(float(r['score']) for r in user_ratings)
    avg_rating = total_score / total_ratings if total_ratings > 0 else 0
    
    # Obtener productos calificados para categorías favoritas
    rated_product_ids = [r['product_id'] for r in user_ratings]
    all_products = ms_datos.get_products()
    
    # Encontrar categorías favoritas
    category_scores = {}
    for rating in user_ratings:
        product = next((p for p in all_products if p['id'] == rating['product_id']), None)
        if product and product.get('category'):
            category = product['category']
            if category not in category_scores:
                category_scores[category] = {'total_score': 0, 'count': 0}
            category_scores[category]['total_score'] += float(rating['score'])
            category_scores[category]['count'] += 1
    
    favorite_categories = [
        {
            'category': cat,
            'avg_score': stats['total_score'] / stats['count'],
            'count': stats['count']
        }
        for cat, stats in category_scores.items()
    ]
    favorite_categories.sort(key=lambda x: x['avg_score'], reverse=True)
    
    return {
        "user_id": user_id,
        "user_name": user.get('name'),
        "total_ratings": total_ratings,
        "average_rating": round(avg_rating, 2),
        "favorite_categories": favorite_categories[:5],
        "rated_products_count": len(rated_product_ids)
    }
