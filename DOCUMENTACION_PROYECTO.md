# 📊 Sistema de Recomendaciones con Microservicios

## 🎯 Visión General del Proyecto

Sistema distribuido de recomendaciones de productos que utiliza **Collaborative Filtering** para generar sugerencias personalizadas. Implementado con arquitectura de microservicios, separando la lógica de datos y recomendaciones en servicios independientes.

---

## 🏗️ Arquitectura del Sistema

### Diagrama de Arquitectura

```
┌─────────────────┐
│   Frontend      │
│   (Astro +      │
│   Tailwind)     │
└────────┬────────┘
         │ HTTP
         ├──────────────────┬──────────────────┐
         │                  │                  │
         ▼                  ▼                  ▼
┌────────────────┐  ┌────────────────┐  ┌─────────────┐
│  MS Datos      │  │ MS Recomend.   │  │ PostgreSQL  │
│  Port: 8000    │◄─┤  Port: 8001    │  │ Port: 5432  │
│  (FastAPI)     │  │  (FastAPI)     │  │  (Docker)   │
└────────┬───────┘  └────────────────┘  └─────────────┘
         │
         │ SQLAlchemy
         ▼
┌─────────────────┐
│   PostgreSQL    │
│   Database      │
└─────────────────┘
```

### Componentes Principales

#### 1. **Frontend (Astro + Tailwind CSS)**
- **Puerto**: 4321
- **Framework**: Astro 5.15.8
- **Estilos**: Tailwind CSS 4.1.17
- **Características**:
  - Server-Side Rendering (SSR)
  - Client-Side Dynamic Loading para recomendaciones
  - Diseño responsive y moderno
  - Dark mode support

#### 2. **MS Datos (Microservicio de Datos)**
- **Puerto**: 8000
- **Framework**: FastAPI 0.121.2
- **Base de datos**: PostgreSQL 15
- **ORM**: SQLAlchemy 2.0.44
- **Responsabilidades**:
  - CRUD de usuarios
  - CRUD de productos
  - CRUD de ratings (calificaciones)
  - Seed de datos de prueba

#### 3. **MS Recomendaciones (Microservicio de Recomendaciones)**
- **Puerto**: 8001
- **Framework**: FastAPI 0.121.2
- **Algoritmo**: Collaborative Filtering con Cosine Similarity
- **Responsabilidades**:
  - Generación de recomendaciones en tiempo real
  - Cálculo de similitud entre usuarios
  - Predicción de scores para productos

#### 4. **Base de Datos (PostgreSQL)**
- **Puerto**: 5432
- **Versión**: 15
- **Deployment**: Docker container
- **Características**:
  - Foreign keys con ON DELETE CASCADE
  - Constraints de integridad (UNIQUE, CHECK)
  - Índices automáticos en primary keys

---

## 📐 Modelo de Datos

### Esquema de Base de Datos

```sql
┌─────────────────────┐
│       users         │
├─────────────────────┤
│ id (BIGSERIAL PK)   │
│ name (VARCHAR 100)  │
│ email (VARCHAR 255) │
│ created_at (TIMESTAMP)│
└──────────┬──────────┘
           │
           │ 1:N
           │
           ▼
┌─────────────────────┐      ┌─────────────────────┐
│      ratings        │ N:1  │     products        │
├─────────────────────┤──────┤─────────────────────┤
│ id (BIGSERIAL PK)   │      │ id (BIGSERIAL PK)   │
│ user_id (FK)        │      │ name (VARCHAR 255)  │
│ product_id (FK)     │      │ category (VARCHAR)  │
│ score (INTEGER 0-5) │      │ description (TEXT)  │
│ created_at (...)    │      │ price (NUMERIC)     │
└─────────────────────┘      │ created_at (...)    │
                             └─────────────────────┘

Constraints:
- ratings: UNIQUE(user_id, product_id)
- ratings: CHECK(score >= 0 AND score <= 5)
- Foreign keys: ON DELETE CASCADE
```

### Modelos SQLAlchemy

**User Model:**
```python
class User(Base):
    __tablename__ = "users"
    id = Column(BigInteger, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    ratings = relationship("Rating", back_populates="user", cascade="all, delete-orphan")
```

**Product Model:**
```python
class Product(Base):
    __tablename__ = "products"
    id = Column(BigInteger, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    category = Column(String(100))
    description = Column(Text)
    price = Column(Numeric(10, 2))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    ratings = relationship("Rating", back_populates="product", cascade="all, delete-orphan")
```

**Rating Model:**
```python
class Rating(Base):
    __tablename__ = "ratings"
    id = Column(BigInteger, primary_key=True, index=True)
    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"))
    product_id = Column(BigInteger, ForeignKey("products.id", ondelete="CASCADE"))
    score = Column(Integer, CheckConstraint('score >= 0 AND score <= 5'))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (UniqueConstraint('user_id', 'product_id', name='uq_user_product'),)
```

---

## 🧠 Algoritmo de Recomendaciones

### Collaborative Filtering con Cosine Similarity

**Flujo del Algoritmo:**

```
1. Usuario selecciona su ID
   ↓
2. Obtener ratings del usuario objetivo
   ↓
3. Obtener todos los ratings del sistema
   ↓
4. Calcular similitud de coseno con otros usuarios
   ↓
5. Encontrar usuarios similares (similarity > min_threshold)
   ↓
6. Predecir scores para productos no calificados
   ↓
7. Ordenar por score predicho (descendente)
   ↓
8. Retornar Top N recomendaciones
```

**Implementación (Pseudocódigo):**

```python
def generate_recommendations(user_id, all_ratings, top_n=10, min_similarity=0.1):
    # 1. Construir matriz usuario-producto
    user_product_matrix = build_matrix(all_ratings)
    
    # 2. Calcular similitud de coseno
    similarities = {}
    for other_user_id in user_product_matrix:
        if other_user_id != user_id:
            similarity = cosine_similarity(
                user_product_matrix[user_id],
                user_product_matrix[other_user_id]
            )
            if similarity >= min_similarity:
                similarities[other_user_id] = similarity
    
    # 3. Predecir scores
    predictions = {}
    for product_id in all_products:
        if user_not_rated(product_id):
            weighted_sum = 0
            similarity_sum = 0
            
            for similar_user, similarity in similarities.items():
                if similar_user_rated(product_id):
                    weighted_sum += similarity * rating_score
                    similarity_sum += similarity
            
            if similarity_sum > 0:
                predictions[product_id] = weighted_sum / similarity_sum
    
    # 4. Ordenar y retornar Top N
    return sorted(predictions.items(), key=lambda x: x[1], reverse=True)[:top_n]
```

**Fórmula de Similitud de Coseno:**

```
                    A · B
similarity = ───────────────────
             ||A|| × ||B||

Donde:
- A: Vector de ratings del usuario A
- B: Vector de ratings del usuario B
- A · B: Producto punto
- ||A||: Norma euclidiana de A
```

**Características del Algoritmo:**
- ✅ Cálculo en tiempo real (sin caché)
- ✅ Parámetros configurables (top_n, min_similarity)
- ✅ Fallback a productos mejor calificados si no hay similitudes
- ✅ Retorna score predicho y nivel de confianza

---

## 🔌 API Endpoints

### MS Datos (localhost:8000)

#### **Usuarios**
```http
GET    /users              # Listar usuarios
GET    /users/{id}         # Obtener usuario por ID
GET    /users/{id}/stats   # Estadísticas del usuario
POST   /users              # Crear usuario
PUT    /users/{id}         # Actualizar usuario
DELETE /users/{id}         # Eliminar usuario
```

#### **Productos**
```http
GET    /products                    # Listar productos
GET    /products/{id}               # Obtener producto por ID
GET    /products/{id}/with-ratings  # Producto con ratings agregados
GET    /products/categories         # Listar categorías únicas
POST   /products                    # Crear producto
PUT    /products/{id}               # Actualizar producto
DELETE /products/{id}               # Eliminar producto
```

#### **Ratings**
```http
GET    /ratings                # Listar todas las calificaciones
GET    /ratings/{id}           # Obtener rating por ID
GET    /ratings/user/{user_id} # Ratings de un usuario
GET    /ratings/product/{pid}  # Ratings de un producto
POST   /ratings                # Crear rating
PUT    /ratings/{id}           # Actualizar rating
DELETE /ratings/{id}           # Eliminar rating
```

#### **Seed (Datos de Prueba)**
```http
POST   /seed/populate  # Poblar BD con datos de ejemplo
DELETE /seed/reset     # Limpiar toda la BD
GET    /seed/stats     # Estadísticas de la BD
```

### MS Recomendaciones (localhost:8001)

```http
GET /recommendations/{user_id}
    ?top_n=10              # Número de recomendaciones
    &min_similarity=0.1    # Similitud mínima

GET /recommendations/{user_id}/stats
    # Estadísticas del usuario para recomendaciones
```

---

## 🛠️ Stack Tecnológico

### Backend

| Tecnología | Versión | Uso |
|------------|---------|-----|
| **Python** | 3.12+ | Lenguaje base |
| **FastAPI** | 0.121.2 | Framework web |
| **Uvicorn** | 0.38.0 | ASGI server |
| **SQLAlchemy** | 2.0.44 | ORM |
| **Psycopg2** | 2.9.9 | PostgreSQL driver |
| **Pydantic** | 2.x | Validación de datos |
| **NumPy** | 1.26.4 | Cálculos numéricos |

### Frontend

| Tecnología | Versión | Uso |
|------------|---------|-----|
| **Astro** | 5.15.8 | Framework SSR |
| **Tailwind CSS** | 4.1.17 | Estilos utility-first |
| **TypeScript** | 5.x | Type safety |
| **pnpm** | 10.22.0 | Package manager |

### Infraestructura

| Tecnología | Versión | Uso |
|------------|---------|-----|
| **PostgreSQL** | 15 | Base de datos |
| **Docker** | Latest | Containerización |
| **uv** | Latest | Python package manager |

---

## 📁 Estructura del Proyecto

```
so/
├── backend/
│   ├── ms-datos/
│   │   ├── src/
│   │   │   └── ms_datos/
│   │   │       ├── __init__.py
│   │   │       ├── main.py              # FastAPI app
│   │   │       ├── database.py          # SQLAlchemy config
│   │   │       ├── models/              # SQLAlchemy models
│   │   │       │   ├── user.py
│   │   │       │   ├── product.py
│   │   │       │   └── rating.py
│   │   │       ├── schemas/             # Pydantic schemas
│   │   │       │   ├── product_schema.py
│   │   │       │   └── rating_schema.py
│   │   │       └── routes/              # Endpoints
│   │   │           ├── users.py
│   │   │           ├── products.py
│   │   │           ├── ratings.py
│   │   │           └── seed.py
│   │   ├── main.py                      # Entry point
│   │   ├── pyproject.toml               # Dependencies
│   │   └── .env                         # Config
│   │
│   └── ms-recomendaciones/
│       ├── src/
│       │   └── ms_recomendacion/
│       │       ├── __init__.py
│       │       ├── main.py              # FastAPI app
│       │       ├── ms_datos_client.py   # HTTP client
│       │       ├── algoritmo/
│       │       │   └── recomendador.py  # Collaborative Filtering
│       │       └── routes/
│       │           └── recommendations.py
│       ├── main.py
│       ├── pyproject.toml
│       └── .env
│
└── frontend/
    └── callous-comet/
        ├── src/
        │   ├── pages/
        │   │   ├── index.astro          # Dashboard
        │   │   ├── products.astro       # Catálogo
        │   │   ├── users.astro          # Lista usuarios
        │   │   └── recommendations.astro # Recomendaciones
        │   ├── layouts/
        │   │   └── Layout.astro         # Layout base
        │   └── styles/
        │       └── global.css           # Tailwind imports
        ├── astro.config.mjs
        ├── tailwind.config.mjs
        ├── package.json
        └── pnpm-lock.yaml
```

---

## 🚀 Guía de Despliegue

### Prerequisitos
- Python 3.12+
- Node.js 18+
- Docker Desktop
- pnpm
- uv (Python package manager)

### Paso 1: Base de Datos

```bash
# Levantar PostgreSQL en Docker
docker run --name postgres-db \
  -e POSTGRES_PASSWORD=mysecretpassword \
  -p 5432:5432 \
  -d postgres:15

# Verificar
docker ps
```

### Paso 2: MS Datos

```bash
# Navegar al directorio
cd backend/ms-datos

# Configurar .env
cat > .env << EOF
DB_HOST=localhost
DB_PORT=5432
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=mysecretpassword
API_HOST=localhost
API_PORT=8000
EOF

# Instalar dependencias y ejecutar
uv run main.py

# En otra terminal, poblar datos de ejemplo
curl -X POST http://localhost:8000/seed/populate
```

### Paso 3: MS Recomendaciones

```bash
# Nueva terminal
cd backend/ms-recomendaciones

# Configurar .env
cat > .env << EOF
MS_DATOS_URL=http://localhost:8000
API_HOST=localhost
API_PORT=8001
EOF

# Ejecutar
uv run main.py
```

### Paso 4: Frontend

```bash
# Nueva terminal
cd frontend/callous-comet

# Instalar dependencias
pnpm install

# Ejecutar en desarrollo
pnpm dev
```

### Verificación

```bash
# Health checks
curl http://localhost:8000/health
curl http://localhost:8001/health

# Probar recomendaciones
curl "http://localhost:8001/recommendations/1?top_n=5"

# Abrir frontend
# http://localhost:4321
```

---

## 🎨 Características del Frontend

### Páginas Implementadas

#### 1. **Dashboard (/) **
- Estadísticas en tiempo real (usuarios, productos, ratings)
- Indicador de estado de microservicios
- Tarjetas informativas del algoritmo y arquitectura
- Enlaces rápidos a todas las secciones

#### 2. **Productos (/products)**
- Grid responsive de productos
- Filtros dinámicos por categoría
- Información completa: nombre, precio, descripción, categoría
- Diseño moderno con gradientes

#### 3. **Usuarios (/users)**
- Lista de usuarios registrados
- Avatars generados con iniciales
- Enlace directo a recomendaciones por usuario
- Información de email y fecha de registro

#### 4. **Recomendaciones (/recommendations)**
- Selector de usuario
- Carga dinámica con JavaScript (client-side)
- Explicación del algoritmo Collaborative Filtering
- Grid de productos recomendados con:
  - Score predicho (estrellas)
  - Nivel de confianza (%)
  - Ranking (#1, #2, etc.)
- Estados de loading, error y vacío

### Características de UX/UI

- ✨ **Dark mode** completo
- 📱 **Responsive design** (mobile-first)
- 🎨 **Gradientes modernos** y sombras dinámicas
- ⚡ **Loading states** con spinners
- 🔄 **Actualizaciones en tiempo real**
- 🎯 **Navegación sticky** siempre visible
- 🌈 **Paleta de colores** consistente (indigo, purple, pink)

---

## 🔧 Configuración Avanzada

### Variables de Entorno

**MS Datos (.env):**
```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=mysecretpassword
API_HOST=localhost
API_PORT=8000
```

**MS Recomendaciones (.env):**
```env
MS_DATOS_URL=http://localhost:8000
API_HOST=localhost
API_PORT=8001
```

### Configuración de CORS

Ambos microservicios tienen CORS habilitado para desarrollo:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción: especificar orígenes
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Connection Pooling (SQLAlchemy)

```python
engine = create_engine(
    DATABASE_URL,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
    connect_args={
        "connect_timeout": 10,
        "options": "-c client_encoding=UTF8"
    }
)
```

---

## 📊 Datos de Ejemplo (Seed)

El endpoint `/seed/populate` crea:

### 10 Usuarios
- Juan Pérez, María García, Carlos López, Ana Martínez, Luis Rodríguez, Laura Sánchez, Diego Torres, Sofía Ramírez, Pedro Flores, Carmen Díaz

### 20 Productos en 4 Categorías

**Electrónica (5):**
- Laptop HP Pavilion ($899.99)
- iPhone 15 Pro ($1199.99)
- Auriculares Sony WH-1000XM5 ($349.99)
- Teclado Mecánico Logitech ($129.99)
- Monitor LG 27" ($449.99)

**Ropa (5):**
- Camiseta Nike Deportiva ($34.99)
- Jeans Levi's 501 ($79.99)
- Zapatillas Adidas Ultraboost ($159.99)
- Chaqueta North Face ($249.99)
- Gorra New Era ($29.99)

**Libros (5):**
- El Quijote de la Mancha ($19.99)
- Cien Años de Soledad ($24.99)
- 1984 - George Orwell ($15.99)
- El Código Da Vinci ($18.99)
- Harry Potter ($22.99)

**Hogar (5):**
- Cafetera Nespresso ($179.99)
- Aspiradora Dyson V11 ($549.99)
- Juego de Sartenes Tefal ($89.99)
- Lámpara LED Philips Hue ($49.99)
- Edredón Nórdico King Size ($119.99)

### ~100 Ratings Aleatorios
- Cada usuario califica entre 5-15 productos
- Scores del 1 al 5
- Distribución aleatoria

---

## 🔍 Testing y Debugging

### Health Checks

```bash
# MS Datos
curl http://localhost:8000/health
# Respuesta: {"status":"healthy","database":"connected"}

# MS Recomendaciones
curl http://localhost:8001/health
# Respuesta: {"status":"healthy","services":{"ms_datos":{"status":"connected"}}}
```

### Swagger UI (Interactive Docs)

- **MS Datos**: http://localhost:8000/docs
- **MS Recomendaciones**: http://localhost:8001/docs

### Logs del Sistema

```bash
# Ver logs de PostgreSQL
docker logs postgres-db

# Los microservicios muestran logs en consola:
# - Peticiones HTTP
# - Queries a BD
# - Errores y excepciones
# - Pasos del algoritmo de recomendaciones
```

---

## 🎓 Metodologías y Buenas Prácticas

### Arquitectura de Microservicios

**Principios aplicados:**
- ✅ **Separation of Concerns**: Datos vs Lógica de negocio
- ✅ **Single Responsibility**: Cada servicio una responsabilidad
- ✅ **Loose Coupling**: Comunicación HTTP, independencia de deployment
- ✅ **API First**: Contratos bien definidos con OpenAPI/Swagger

### Patrones de Diseño

**Repository Pattern** (implícito en SQLAlchemy):
```python
# Abstracción de acceso a datos
db.query(User).filter(User.id == user_id).first()
```

**Dependency Injection** (FastAPI):
```python
def get_recommendations(
    user_id: int,
    db: Session = Depends(get_db)  # DI
):
    ...
```

**DTO Pattern** (Pydantic Schemas):
```python
class ProductResponse(BaseModel):
    id: int
    name: str
    category: str
    # Separación de modelo DB vs API
```

### Clean Code

- 📝 **Docstrings** en todas las funciones
- 🏷️ **Type hints** completos
- 📦 **Modularización** por responsabilidades
- 🧪 **Validación** con Pydantic
- 🔒 **Constraints** en BD para integridad

### RESTful API Design

- ✅ Verbos HTTP correctos (GET, POST, PUT, DELETE)
- ✅ Rutas semánticas (`/users/{id}/stats`)
- ✅ Códigos de estado apropiados (200, 201, 404, 500)
- ✅ Respuestas JSON consistentes
- ✅ Query parameters para filtros

---

## 🚧 Posibles Mejoras Futuras

### Performance
- [ ] Implementar caché Redis para recomendaciones
- [ ] Paginación en endpoints de listado
- [ ] Índices compuestos en BD
- [ ] Connection pooling optimizado

### Algoritmo
- [ ] Matrix Factorization (SVD)
- [ ] Content-Based Filtering híbrido
- [ ] Deep Learning con embeddings
- [ ] A/B testing de algoritmos

### Features
- [ ] Sistema de autenticación (JWT)
- [ ] Ratings en tiempo real (WebSockets)
- [ ] Explicabilidad de recomendaciones
- [ ] Feedback loop (mejorar con clicks)

### DevOps
- [ ] Docker Compose multi-container
- [ ] CI/CD con GitHub Actions
- [ ] Tests unitarios y de integración
- [ ] Monitoring con Prometheus + Grafana
- [ ] Logging centralizado

---

## 📝 Conclusiones

Este proyecto demuestra:

1. **Arquitectura Moderna**: Microservicios desacoplados y escalables
2. **Stack Actual**: FastAPI + Astro + PostgreSQL + Docker
3. **ML Aplicado**: Collaborative Filtering en producción
4. **Full Stack**: Backend robusto + Frontend moderno
5. **Buenas Prácticas**: Clean Code, REST API, Type Safety

**Tecnologías clave aprendidas:**
- Diseño de microservicios
- Algoritmos de recomendación
- ORMs (SQLAlchemy 2.0)
- FastAPI + Async
- Astro SSR + Client-Side
- Docker containerization

---

## 👨‍💻 Autor

**Proyecto desarrollado para el curso de Sistemas Operativos + Bases de Datos**

Fecha: Noviembre 2025

---

## 📚 Referencias

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Astro Documentation](https://docs.astro.build/)
- [SQLAlchemy 2.0 Documentation](https://docs.sqlalchemy.org/)
- [Collaborative Filtering - Wikipedia](https://en.wikipedia.org/wiki/Collaborative_filtering)
- [Tailwind CSS Documentation](https://tailwindcss.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
