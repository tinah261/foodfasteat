"""
Modèle Rating - Évaluations
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Rating(Base):
    """Modèle évaluation"""
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, index=True)
    
    # Relations
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), unique=True, nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    courier_id = Column(Integer, ForeignKey("couriers.id"), nullable=True, index=True)
    
    # Notations (1-5 étoiles)
    overall_rating = Column(Float, nullable=False)  # Note globale
    restaurant_rating = Column(Float, nullable=True)  # Note du restaurant
    food_quality_rating = Column(Float, nullable=True)  # Qualité de la nourriture
    courier_rating = Column(Float, nullable=True)  # Note du livreur
    delivery_time_rating = Column(Float, nullable=True)  # Temps de livraison
    
    # Commentaires
    comment = Column(Text, nullable=True)
    restaurant_comment = Column(Text, nullable=True)
    courier_comment = Column(Text, nullable=True)
    
    # Critères supplémentaires
    packaging_quality = Column(Integer, nullable=True)  # 1-5
    temperature_appropriate = Column(Boolean, nullable=True)  # Température correcte
    order_accuracy = Column(Boolean, nullable=True)  # Commande conforme
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    customer = relationship("User", back_populates="ratings_given", foreign_keys=[customer_id])
    order = relationship("Order", back_populates="rating")
    restaurant = relationship("Restaurant", back_populates="ratings")
    courier = relationship("Courier", back_populates="ratings", foreign_keys=[courier_id])

    def __repr__(self):
        return f"<Rating(id={self.id}, order_id={self.order_id}, overall={self.overall_rating})>"

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None