"""
Configuration de la base de données PostgreSQL + PostGIS
"""
from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
from geoalchemy2 import Geometry

from app.config import settings

# Création du moteur SQLAlchemy
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DATABASE_ECHO,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# Session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base pour les modèles
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dépendance pour obtenir une session de base de données
    Usage: db: Session = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Initialise la base de données (création des tables)
    À appeler au démarrage de l'application
    """
    # Import des modèles pour que SQLAlchemy les connaisse
    from app.models import user, restaurant, menu, order, courier, rating
    
    # Créer toutes les tables
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully")


def check_db_connection() -> bool:
    """
    Vérifie la connexion à la base de données
    """
    try:
        db = SessionLocal()
        # CORRECTION ICI : utiliser text()
        db.execute(text("SELECT 1"))
        db.close()
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False