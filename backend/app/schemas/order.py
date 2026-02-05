"""
Schemas pour Order et OrderItem
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.order import OrderStatus, PaymentMethod, PaymentStatus


class OrderItemBase(BaseModel):
    """Schema de base pour OrderItem"""
    menu_item_id: int
    quantity: int = Field(..., ge=1)
    customizations: Optional[Dict[str, Any]] = None
    special_instructions: Optional[str] = Field(None, max_length=500)
    
    @validator('quantity')
    def validate_quantity(cls, v):
        if v < 1:
            raise ValueError('La quantité doit être au moins 1')
        if v > 50:
            raise ValueError('La quantité ne peut pas dépasser 50')
        return v


class OrderItemCreate(OrderItemBase):
    """Schema pour création d'un item de commande"""
    pass


class OrderItemResponse(BaseModel):
    """Schema de réponse pour OrderItem"""
    id: int
    menu_item_id: int
    name: str
    price: float
    quantity: int
    customizations: Optional[Dict[str, Any]] = None
    special_instructions: Optional[str] = None
    subtotal: float
    created_at: datetime
    
    class Config:
        from_attributes = True


class OrderCreate(BaseModel):
    """Schema pour création de commande"""
    restaurant_id: int
    delivery_address: str = Field(..., min_length=1, max_length=500)
    delivery_city: str = Field(..., min_length=1, max_length=100)
    delivery_postal_code: Optional[str] = Field(None, max_length=20)
    delivery_latitude: float = Field(..., ge=-90, le=90)
    delivery_longitude: float = Field(..., ge=-180, le=180)
    customer_phone: str = Field(..., pattern=r'^\+?[\d\s\-()]+$')
    customer_notes: Optional[str] = Field(None, max_length=1000)
    payment_method: PaymentMethod
    discount: float = Field(default=0.0, ge=0)
    items: List[OrderItemCreate] = Field(..., min_items=1)
    
    @validator('items')
    def validate_items(cls, v):
        if not v:
            raise ValueError('La commande doit contenir au moins un item')
        return v


class OrderUpdate(BaseModel):
    """Schema pour mise à jour de commande"""
    customer_notes: Optional[str] = Field(None, max_length=1000)
    
    class Config:
        extra = "forbid"


class OrderStatusUpdate(BaseModel):
    """Schema pour mise à jour du statut de commande"""
    status: OrderStatus


class OrderResponse(BaseModel):
    """Schema de réponse pour Order"""
    id: int
    order_number: str
    customer_id: int
    restaurant_id: int
    courier_id: Optional[int] = None
    status: OrderStatus
    
    # Adresse de livraison
    delivery_address: str
    delivery_city: str
    delivery_postal_code: Optional[str] = None
    delivery_latitude: float
    delivery_longitude: float
    
    # Distance et temps
    delivery_distance_km: float
    estimated_delivery_time: int
    
    # Contact
    customer_phone: str
    customer_notes: Optional[str] = None
    
    # Montants
    subtotal: float
    delivery_fee: float
    tax: float
    discount: float
    total_price: float
    
    # Paiement
    payment_method: PaymentMethod
    payment_status: PaymentStatus
    
    # Items
    items: List[OrderItemResponse]
    
    # Timestamps
    created_at: datetime
    confirmed_at: Optional[datetime] = None
    prepared_at: Optional[datetime] = None
    picked_up_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class OrderListResponse(BaseModel):
    """Schema pour liste paginée de commandes"""
    total: int
    skip: int
    limit: int
    items: List[OrderResponse]