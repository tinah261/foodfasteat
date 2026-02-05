"""
Schemas pour Restaurant
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List
from datetime import datetime


class RestaurantBase(BaseModel):
    """Schema de base pour Restaurant"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    address: str = Field(..., min_length=1, max_length=500)
    city: str = Field(..., min_length=1, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    phone: str = Field(..., pattern=r'^\+?[\d\s\-()]+$')
    email: Optional[EmailStr] = None
    cuisine_type: Optional[str] = Field(None, max_length=100)
    delivery_fee: float = Field(default=2.5, ge=0)
    minimum_order: float = Field(default=10.0, ge=0)
    average_delivery_time: int = Field(default=30, ge=0)


class RestaurantCreate(RestaurantBase):
    """
    Schema pour création de restaurant
    
    🔥 NOUVEAU: Ajout du champ owner_id pour permettre à l'admin
    de créer un restaurant pour n'importe quel utilisateur
    """
    owner_id: Optional[int] = Field(
        None, 
        description="ID du propriétaire (admin uniquement). Si non fourni, utilise l'utilisateur connecté."
    )
    
    class Config:
        schema_extra = {
            "example": {
                "name": "Pizza Paradise",
                "description": "Les meilleures pizzas de la ville",
                "address": "123 Rue de la Pizza",
                "city": "Antananarivo",
                "postal_code": "101",
                "latitude": -18.8792,
                "longitude": 47.5079,
                "phone": "+261340000010",
                "email": "contact@pizzaparadise.com",
                "cuisine_type": "Italien",
                "delivery_fee": 2.5,
                "minimum_order": 10.0,
                "average_delivery_time": 30,
                "owner_id": 3  # Optionnel, admin uniquement
            }
        }


class RestaurantUpdate(BaseModel):
    """Schema pour mise à jour de restaurant"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    address: Optional[str] = Field(None, min_length=1, max_length=500)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    phone: Optional[str] = Field(None, pattern=r'^\+?[\d\s\-()]+$')
    email: Optional[EmailStr] = None
    cuisine_type: Optional[str] = Field(None, max_length=100)
    delivery_fee: Optional[float] = Field(None, ge=0)
    minimum_order: Optional[float] = Field(None, ge=0)
    average_delivery_time: Optional[int] = Field(None, ge=0)
    logo_url: Optional[str] = None
    cover_url: Optional[str] = None
    
    class Config:
        extra = "forbid"


class RestaurantResponse(RestaurantBase):
    """Schema de réponse pour Restaurant"""
    id: int
    owner_id: int
    is_open: bool
    is_active: bool
    average_rating: float
    total_ratings: int
    logo_url: Optional[str] = None
    cover_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class RestaurantListResponse(BaseModel):
    """Schema pour liste paginée de restaurants"""
    total: int
    skip: int
    limit: int
    items: List[RestaurantResponse]