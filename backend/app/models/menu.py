"""
Modèle MenuItem - Éléments du menu
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class MenuItem(Base):
    """Modèle élément de menu"""
    __tablename__ = "menu_items"

    id = Column(Integer, primary_key=True, index=True)
    
    # Restaurant
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    
    # Informations de base
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    
    # Prix et disponibilité
    price = Column(Float, nullable=False)
    is_available = Column(Boolean, default=True, nullable=False, index=True)
    
    # Catégorie
    category = Column(String(100), nullable=True, index=True)  # Pizza, Burger, Dessert, etc.
    
    # Informations nutritionnelles
    calories = Column(Integer, nullable=True)
    is_vegetarian = Column(Boolean, default=False, nullable=False)
    is_vegan = Column(Boolean, default=False, nullable=False)
    is_gluten_free = Column(Boolean, default=False, nullable=False)
    allergens = Column(Text, nullable=True)  # JSON string ou comma-separated
    
    # Temps de préparation (minutes)
    preparation_time = Column(Integer, default=15, nullable=False)
    
    # Image
    image_url = Column(String(500), nullable=True)
    
    # Popularité
    order_count = Column(Integer, default=0, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    restaurant = relationship("Restaurant", back_populates="menu_items")
    order_items = relationship("OrderItem", back_populates="menu_item")

    def __repr__(self):
        return f"<MenuItem(id={self.id}, name='{self.name}', price={self.price})>"

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None