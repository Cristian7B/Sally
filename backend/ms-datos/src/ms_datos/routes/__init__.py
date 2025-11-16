from .users import router as users_router
from .products import router as products_router
from .ratings import router as ratings_router

__all__ = ["users_router", "products_router", "ratings_router"]
