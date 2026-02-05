"""
Modèle Courier - Livreurs
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geography
import enum

from app.database import Base


class VehicleType(str, enum.Enum):
    """Types de véhicules"""
    BICYCLE = "bicycle"
    MOTORCYCLE = "motorcycle"
    CAR = "car"
    SCOOTER = "scooter"


class CourierStatus(str, enum.Enum):
    """Statuts du livreur"""
    AVAILABLE = "available"      # Disponible pour livraison
    BUSY = "busy"               # En cours de livraison
    OFFLINE = "offline"         # Hors ligne


class Courier(Base):
    """Modèle livreur"""
    __tablename__ = "couriers"

    id = Column(Integer, primary_key=True, index=True)
    
    # Lien avec User (role=courier)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Informations personnelles
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    
    # Véhicule
    vehicle_type = Column(SQLEnum(VehicleType), nullable=False)
    vehicle_model = Column(String(100), nullable=True)
    vehicle_plate_number = Column(String(50), nullable=True)
    
    # Documents
    driver_license_number = Column(String(100), nullable=True)
    
    # Contact d'urgence
    emergency_contact_name = Column(String(255), nullable=True)
    emergency_contact_phone = Column(String(20), nullable=True)
    
    # Position actuelle (mise à jour en temps réel)
    current_location = Column(
        Geography(geometry_type='POINT', srid=4326),
        nullable=True
    )
    current_latitude = Column(Float, nullable=True)
    current_longitude = Column(Float, nullable=True)
    last_location_update = Column(DateTime(timezone=True), nullable=True)
    
    # Statut
    status = Column(
        SQLEnum(CourierStatus),
        default=CourierStatus.OFFLINE,
        nullable=False,
        index=True
    )
    is_available = Column(Boolean, default=False, nullable=False, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    


    current_orders = Column(Integer, default=0, nullable=False)


    # Paramètres de livraison
    max_delivery_distance = Column(Float, default=10.0, nullable=False)  # km
    



    # Statistiques
    total_deliveries = Column(Integer, default=0, nullable=False)
    successful_deliveries = Column(Integer, default=0, nullable=False)
    cancelled_deliveries = Column(Integer, default=0, nullable=False)
    
    # Notation
    average_rating = Column(Float, default=0.0, nullable=False)
    total_ratings = Column(Integer, default=0, nullable=False)
    
    # Revenus (optionnel)
    total_earnings = Column(Float, default=0.0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="courier")
    orders = relationship("Order", back_populates="courier")
    ratings = relationship("Rating", back_populates="courier", foreign_keys="Rating.courier_id")

    def __repr__(self):
        return f"<Courier(id={self.id}, name='{self.first_name} {self.last_name}', status='{self.status}')>"

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None