"""
Point d'entrée principal de l'application FastAPI
"""
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
import time
import logging

from app.config import settings
from app.database import init_db, check_db_connection
from app.core.exceptions import AppException

# Import des routers
from app.api.v1 import (
    auth,
    users,
    restaurants,
    menu,
    orders,
    couriers,
    ratings
)

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Création de l'application FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API de livraison de repas à domicile",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Middleware pour logger les requêtes
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log toutes les requêtes"""
    start_time = time.time()
    
    # Log de la requête entrante
    logger.info(f"📥 {request.method} {request.url.path}")
    
    response = await call_next(request)
    
    # Calcul du temps de traitement
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    
    # Log de la réponse
    logger.info(
        f"📤 {request.method} {request.url.path} - "
        f"Status: {response.status_code} - "
        f"Time: {process_time:.3f}s"
    )
    
    return response


# Gestionnaire d'erreurs pour les exceptions de validation
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Gestion des erreurs de validation"""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": exc.errors(),
            "body": exc.body
        }
    )


# Gestionnaire d'erreurs pour les exceptions SQLAlchemy
@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    """Gestion des erreurs de base de données"""
    logger.error(f"Database error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Database error occurred"}
    )


# Gestionnaire d'erreurs pour les exceptions custom
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    """Gestion des exceptions custom de l'application"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


# Event handlers
@app.on_event("startup")
async def startup_event():
    """Actions au démarrage de l'application"""
    logger.info("🚀 Starting Food Delivery API...")
    
    # Vérifier la connexion à la base de données
    if check_db_connection():
        logger.info("✅ Database connection successful")
        # Initialiser la base de données
        init_db()
    else:
        logger.error("❌ Database connection failed!")
    
    logger.info(f"✅ {settings.APP_NAME} v{settings.APP_VERSION} started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Actions à l'arrêt de l'application"""
    logger.info("👋 Shutting down Food Delivery API...")


# Routes racine
@app.get("/", tags=["Root"])
async def root():
    """Route racine"""
    return {
        "message": "Welcome to Food Delivery API",
        "version": settings.APP_VERSION,
        "docs": "/api/docs"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Vérification de l'état de l'application"""
    db_status = check_db_connection()
    
    return {
        "status": "healthy" if db_status else "unhealthy",
        "version": settings.APP_VERSION,
        "database": "connected" if db_status else "disconnected"
    }


@app.get("/api/info", tags=["Info"])
async def api_info():
    """Informations sur l'API"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "debug": settings.DEBUG,
        "docs_url": "/api/docs",
        "redoc_url": "/api/redoc"
    }


# Inclusion des routers
app.include_router(
    auth.router,
    prefix=f"{settings.API_V1_PREFIX}/auth",
    tags=["Authentication"]
)

app.include_router(
    users.router,
    prefix=f"{settings.API_V1_PREFIX}/users",
    tags=["Users"]
)

app.include_router(
    restaurants.router,
    prefix=f"{settings.API_V1_PREFIX}/restaurants",
    tags=["Restaurants"]
)

app.include_router(
    menu.router,
    prefix=f"{settings.API_V1_PREFIX}/menu",
    tags=["Menu"]
)

app.include_router(
    orders.router,
    prefix=f"{settings.API_V1_PREFIX}/orders",
    tags=["Orders"]
)

app.include_router(
    couriers.router,
    prefix=f"{settings.API_V1_PREFIX}/couriers",
    tags=["Couriers"]
)

app.include_router(
    ratings.router,
    prefix=f"{settings.API_V1_PREFIX}/ratings",
    tags=["Ratings"]
)


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )