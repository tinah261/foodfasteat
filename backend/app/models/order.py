"""
Modèles Order et OrderItem
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum as SQLEnum, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geography
import enum

from app.database import Base


class OrderStatus(str, enum.Enum):
    """Statuts de commande"""
    PENDING = "pending"              # En attente de confirmation
    CONFIRMED = "confirmed"          # Confirmée par le restaurant
    PREPARING = "preparing"          # En préparation
    READY = "ready"                  # Prête pour livraison
    PICKED_UP = "picked_up"          # Récupérée par le livreur
    DELIVERING = "delivering"        # En cours de livraison
    DELIVERED = "delivered"          # Livrée
    CANCELLED = "cancelled"          # Annulée


class PaymentMethod(str, enum.Enum):
    """Méthodes de paiement"""
    CARD = "card"
    CASH = "cash"
    MOBILE_MONEY = "mobile_money"


class PaymentStatus(str, enum.Enum):
    """Statuts de paiement"""
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"


class Order(Base):
    """Modèle commande"""
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    
    # Numéro de commande unique
    order_number = Column(String(50), unique=True, nullable=False, index=True)
    
    # Relations
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    courier_id = Column(Integer, ForeignKey("couriers.id"), nullable=True, index=True)
    
    # Statut
    status = Column(
        SQLEnum(OrderStatus),
        default=OrderStatus.PENDING,
        nullable=False,
        index=True
    )
    
    # Adresse de livraison
    delivery_address = Column(String(500), nullable=False)
    delivery_city = Column(String(100), nullable=False)
    delivery_postal_code = Column(String(20), nullable=True)
    
    # Géolocalisation de la livraison
    delivery_location = Column(
        Geography(geometry_type='POINT', srid=4326),
        nullable=False
    )
    delivery_latitude = Column(Float, nullable=False)
    delivery_longitude = Column(Float, nullable=False)
    
    # Distance et temps
    delivery_distance_km = Column(Float, nullable=False)  # Calculé avec geopy
    estimated_delivery_time = Column(Integer, nullable=False)  # minutes
    
    # Contact client
    customer_phone = Column(String(20), nullable=False)
    customer_notes = Column(Text, nullable=True)
    
    # Montants
    subtotal = Column(Float, nullable=False)  # Total des items
    delivery_fee = Column(Float, nullable=False)  # Frais de livraison
    tax = Column(Float, default=0.0, nullable=False)  # TVA
    discount = Column(Float, default=0.0, nullable=False)  # Réduction
    total_price = Column(Float, nullable=False)  # Total final
    
    # Paiement
    payment_method = Column(SQLEnum(PaymentMethod), nullable=False)
    payment_status = Column(
        SQLEnum(PaymentStatus),
        default=PaymentStatus.PENDING,
        nullable=False
    )
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    confirmed_at = Column(DateTime(timezone=True), nullable=True)
    prepared_at = Column(DateTime(timezone=True), nullable=True)
    picked_up_at = Column(DateTime(timezone=True), nullable=True)
    delivered_at = Column(DateTime(timezone=True), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    customer = relationship("User", back_populates="orders", foreign_keys=[customer_id])
    restaurant = relationship("Restaurant", back_populates="orders")
    courier = relationship("Courier", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    rating = relationship("Rating", back_populates="order", uselist=False)

    def __repr__(self):
        return f"<Order(id={self.id}, number='{self.order_number}', status='{self.status}')>"


class OrderItem(Base):
    """Modèle élément de commande"""
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    
    # Relations
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    menu_item_id = Column(Integer, ForeignKey("menu_items.id"), nullable=False)
    
    # Détails de l'item au moment de la commande
    name = Column(String(255), nullable=False)  # Snapshot du nom
    price = Column(Float, nullable=False)  # Prix unitaire au moment de la commande
    quantity = Column(Integer, nullable=False)
    
    # Personnalisation
    customizations = Column(JSON, nullable=True)  # {"size": "large", "extras": [...]}
    special_instructions = Column(Text, nullable=True)
    
    # Sous-total
    subtotal = Column(Float, nullable=False)  # price * quantity
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationships
    order = relationship("Order", back_populates="items")
    menu_item = relationship("MenuItem", back_populates="order_items")

    def __repr__(self):
        return f"<OrderItem(id={self.id}, name='{self.name}', quantity={self.quantity})>"