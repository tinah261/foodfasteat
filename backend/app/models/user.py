"""
Modèle User - Utilisateurs multi-rôles
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from app.database import Base


class UserRole(str, enum.Enum):
    """Rôles des utilisateurs"""
    CLIENT = "client"
    RESTAURANT = "restaurant"
    COURIER = "courier"
    ADMIN = "admin"


class User(Base):
    """Modèle utilisateur"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    
    # Rôle de l'utilisateur
    role = Column(
        SQLEnum(UserRole),
        nullable=False,
        default=UserRole.CLIENT,
        index=True
    )
    
    # Statut
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)  # Soft delete
    
    # Avatar (optionnel)
    avatar_url = Column(String(500), nullable=True)
    
    # Relationships
    # Un utilisateur peut avoir un restaurant (si role=restaurant)
    restaurant = relationship("Restaurant", back_populates="owner", uselist=False)
    
    # Un utilisateur peut avoir un profil courier (si role=courier)
    courier = relationship("Courier", back_populates="user", uselist=False)
    
    # Commandes (si client)
    orders = relationship("Order", back_populates="customer", foreign_keys="Order.customer_id")
    
    # Ratings donnés
    ratings_given = relationship("Rating", back_populates="customer", foreign_keys="Rating.customer_id")

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"

    @property
    def is_deleted(self) -> bool:
        """Vérifie si l'utilisateur est supprimé (soft delete)"""
        return self.deleted_at is not None