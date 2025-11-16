from typing import List, Dict, Any, Tuple
import logging
from collections import defaultdict
import math

logger = logging.getLogger(__name__)


class RecommendationEngine:
    """
    Motor de recomendaciones basado en Collaborative Filtering (filtrado colaborativo)
    usando similitud de coseno entre usuarios
    """
    
    def __init__(self):
        """Inicializar el motor de recomendaciones"""
        pass
    
    def calculate_cosine_similarity(
        self,
        ratings_user_a: Dict[int, float],
        ratings_user_b: Dict[int, float]
    ) -> float:
        """
        Calcular la similitud de coseno entre dos usuarios
        
        Args:
            ratings_user_a: Dict {product_id: score} del usuario A
            ratings_user_b: Dict {product_id: score} del usuario B
            
        Returns:
            Similitud de coseno (0 a 1)
        """
        # Encontrar productos calificados por ambos usuarios
        common_products = set(ratings_user_a.keys()) & set(ratings_user_b.keys())
        
        if not common_products:
            return 0.0
        
        # Calcular producto punto y magnitudes
        dot_product = sum(
            ratings_user_a[product_id] * ratings_user_b[product_id]
            for product_id in common_products
        )
        
        magnitude_a = math.sqrt(sum(score ** 2 for score in ratings_user_a.values()))
        magnitude_b = math.sqrt(sum(score ** 2 for score in ratings_user_b.values()))
        
        if magnitude_a == 0 or magnitude_b == 0:
            return 0.0
        
        similarity = dot_product / (magnitude_a * magnitude_b)
        return similarity
    
    def find_similar_users(
        self,
        target_user_id: int,
        all_ratings: List[Dict[str, Any]],
        target_user_ratings: List[Dict[str, Any]],
        top_n: int = 10
    ) -> List[Tuple[int, float]]:
        """
        Encontrar los usuarios más similares al usuario objetivo
        
        Args:
            target_user_id: ID del usuario objetivo
            all_ratings: Todas las calificaciones del sistema
            target_user_ratings: Calificaciones del usuario objetivo
            top_n: Número de usuarios similares a retornar
            
        Returns:
            Lista de tuplas (user_id, similarity_score) ordenadas por similitud
        """
        # Convertir ratings del usuario objetivo a dict {product_id: score}
        target_ratings_dict = {
            int(rating['product_id']): float(rating['score'])
            for rating in target_user_ratings
        }
        
        if not target_ratings_dict:
            logger.warning(f"Usuario {target_user_id} no tiene calificaciones")
            return []
        
        # Agrupar ratings por usuario
        user_ratings_map = defaultdict(dict)
        for rating in all_ratings:
            user_id = int(rating['user_id'])
            product_id = int(rating['product_id'])
            score = float(rating['score'])
            
            if user_id != target_user_id:
                user_ratings_map[user_id][product_id] = score
        
        # Calcular similitud con cada usuario
        similarities = []
        for other_user_id, other_ratings in user_ratings_map.items():
            similarity = self.calculate_cosine_similarity(target_ratings_dict, other_ratings)
            if similarity > 0:
                similarities.append((other_user_id, similarity))
        
        # Ordenar por similitud descendente y tomar top N
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_n]
    
    def generate_recommendations(
        self,
        user_id: int,
        all_ratings: List[Dict[str, Any]],
        user_ratings: List[Dict[str, Any]],
        all_products: List[Dict[str, Any]],
        top_n: int = 10,
        min_similarity: float = 0.1
    ) -> List[Dict[str, Any]]:
        """
        Generar recomendaciones para un usuario basadas en collaborative filtering
        
        Args:
            user_id: ID del usuario
            all_ratings: Todas las calificaciones del sistema
            user_ratings: Calificaciones del usuario
            all_products: Todos los productos disponibles
            top_n: Número de recomendaciones a generar
            min_similarity: Similitud mínima para considerar un usuario
            
        Returns:
            Lista de productos recomendados con score predicho
        """
        logger.info(f"Generando recomendaciones para usuario {user_id}")
        
        # Productos ya calificados por el usuario
        rated_product_ids = {int(rating['product_id']) for rating in user_ratings}
        
        # Si el usuario no tiene ratings, recomendar productos mejor calificados
        if not user_ratings:
            logger.info(f"Usuario {user_id} sin calificaciones, usando productos mejor calificados")
            return self._get_top_rated_products(all_ratings, all_products, top_n)
        
        # Encontrar usuarios similares
        similar_users = self.find_similar_users(user_id, all_ratings, user_ratings, top_n=20)
        
        if not similar_users:
            logger.info(f"No se encontraron usuarios similares para {user_id}")
            return self._get_top_rated_products(all_ratings, all_products, top_n)
        
        # Filtrar usuarios con similitud mínima
        similar_users = [(uid, sim) for uid, sim in similar_users if sim >= min_similarity]
        
        if not similar_users:
            logger.info(f"No hay usuarios con similitud >= {min_similarity}")
            return self._get_top_rated_products(all_ratings, all_products, top_n)
        
        logger.info(f"Encontrados {len(similar_users)} usuarios similares")
        
        # Calcular score predicho para productos no calificados
        product_scores = defaultdict(lambda: {'total_score': 0.0, 'total_similarity': 0.0})
        
        for similar_user_id, similarity in similar_users:
            # Obtener ratings del usuario similar
            similar_user_ratings = [
                r for r in all_ratings
                if int(r['user_id']) == similar_user_id
            ]
            
            for rating in similar_user_ratings:
                product_id = int(rating['product_id'])
                score = float(rating['score'])
                
                # Solo considerar productos no calificados por el usuario objetivo
                if product_id not in rated_product_ids:
                    product_scores[product_id]['total_score'] += score * similarity
                    product_scores[product_id]['total_similarity'] += similarity
        
        # Calcular score promedio ponderado
        recommendations = []
        for product_id, scores in product_scores.items():
            if scores['total_similarity'] > 0:
                predicted_score = scores['total_score'] / scores['total_similarity']
                
                # Buscar información del producto
                product = next((p for p in all_products if int(p['id']) == product_id), None)
                
                if product:
                    recommendations.append({
                        'product_id': product_id,
                        'name': product.get('name', 'Unknown'),
                        'category': product.get('category'),
                        'price': product.get('price'),
                        'predicted_score': round(predicted_score, 2),
                        'confidence': min(scores['total_similarity'] / len(similar_users), 1.0)
                    })
        
        # Ordenar por score predicho y tomar top N
        recommendations.sort(key=lambda x: x['predicted_score'], reverse=True)
        
        result = recommendations[:top_n]
        logger.info(f"Generadas {len(result)} recomendaciones para usuario {user_id}")
        
        return result
    
    def _get_top_rated_products(
        self,
        all_ratings: List[Dict[str, Any]],
        all_products: List[Dict[str, Any]],
        top_n: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Obtener productos mejor calificados globalmente (fallback)
        
        Args:
            all_ratings: Todas las calificaciones
            all_products: Todos los productos
            top_n: Número de productos a retornar
            
        Returns:
            Lista de productos mejor calificados
        """
        # Calcular promedio de rating por producto
        product_ratings = defaultdict(lambda: {'total_score': 0.0, 'count': 0})
        
        for rating in all_ratings:
            product_id = int(rating['product_id'])
            score = float(rating['score'])
            
            product_ratings[product_id]['total_score'] += score
            product_ratings[product_id]['count'] += 1
        
        # Calcular promedio y crear recomendaciones
        recommendations = []
        for product_id, stats in product_ratings.items():
            if stats['count'] > 0:
                avg_score = stats['total_score'] / stats['count']
                
                # Buscar información del producto
                product = next((p for p in all_products if int(p['id']) == product_id), None)
                
                if product:
                    recommendations.append({
                        'product_id': product_id,
                        'name': product.get('name', 'Unknown'),
                        'category': product.get('category'),
                        'price': product.get('price'),
                        'predicted_score': round(avg_score, 2),
                        'confidence': min(stats['count'] / 10, 1.0),  # Mayor confianza con más ratings
                        'rating_count': stats['count']
                    })
        
        # Ordenar por score promedio y número de ratings
        recommendations.sort(
            key=lambda x: (x['predicted_score'], x.get('rating_count', 0)),
            reverse=True
        )
        
        return recommendations[:top_n]


# Instancia global del motor de recomendaciones
recommendation_engine = RecommendationEngine()


def get_recommendation_engine() -> RecommendationEngine:
    """
    Dependencia para obtener el motor de recomendaciones
    """
    return recommendation_engine
