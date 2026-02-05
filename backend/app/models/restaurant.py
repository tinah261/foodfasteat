"""
Modèle Restaurant
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geography

from app.database import Base


class Restaurant(Base):
    """Modèle restaurant"""
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True, index=True)
    
    # Propriétaire (User avec role=restaurant)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Informations de base
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # Adresse
    address = Column(String(500), nullable=False)
    city = Column(String(100), nullable=False, index=True)
    postal_code = Column(String(20), nullable=True)
    
    # Géolocalisation (PostGIS)
    # POINT(longitude latitude) - SRID 4326 = WGS84
    location = Column(
        Geography(geometry_type='POINT', srid=4326),
        nullable=False
    )
    
    # Coordonnées séparées pour faciliter les requêtes
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # Contact
    phone = Column(String(20), nullable=False)
    email = Column(String(255), nullable=True)
    
    # Informations métier
    cuisine_type = Column(String(100), nullable=True, index=True)
    
    # Paramètres de livraison
    delivery_fee = Column(Float, default=2.5, nullable=False)
    minimum_order = Column(Float, default=10.0, nullable=False)
    average_delivery_time = Column(Integer, default=30, nullable=False)  # minutes
    
    # Statut
    is_open = Column(Boolean, default=True, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Notation moyenne (calculée)
    average_rating = Column(Float, default=0.0, nullable=False)
    total_ratings = Column(Integer, default=0, nullable=False)
    
    # Images
    logo_url = Column(String(500), nullable=True)
    cover_url = Column(String(500), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    owner = relationship("User", back_populates="restaurant")
    menu_items = relationship("MenuItem", back_populates="restaurant", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="restaurant")
    ratings = relationship("Rating", back_populates="restaurant")

    def __repr__(self):
        return f"<Restaurant(id={self.id}, name='{self.name}', city='{self.city}')>"

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None