"""
Schemas pour MenuItem
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime


class MenuItemBase(BaseModel):
    """Schema de base pour MenuItem"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    price: float = Field(..., gt=0)
    category: Optional[str] = Field(None, max_length=100)
    calories: Optional[int] = Field(None, ge=0)
    is_vegetarian: bool = False
    is_vegan: bool = False
    is_gluten_free: bool = False
    allergens: Optional[str] = None
    preparation_time: int = Field(default=15, ge=0)
    
    @validator('price')
    def validate_price(cls, v):
        """Valide que le prix est positif et raisonnable"""
        if v <= 0:
            raise ValueError('Le prix doit être supérieur à 0')
        if v > 10000:
            raise ValueError('Le prix semble trop élevé')
        return round(v, 2)


class MenuItemCreate(MenuItemBase):
    """Schema pour création d'un item de menu"""
    pass


class MenuItemUpdate(BaseModel):
    """Schema pour mise à jour d'un item de menu"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    category: Optional[str] = Field(None, max_length=100)
    calories: Optional[int] = Field(None, ge=0)
    is_vegetarian: Optional[bool] = None
    is_vegan: Optional[bool] = None
    is_gluten_free: Optional[bool] = None
    allergens: Optional[str] = None
    preparation_time: Optional[int] = Field(None, ge=0)
    image_url: Optional[str] = None
    
    class Config:
        extra = "forbid"
    
    @validator('price')
    def validate_price(cls, v):
        if v is not None:
            if v <= 0:
                raise ValueError('Le prix doit être supérieur à 0')
            if v > 10000:
                raise ValueError('Le prix semble trop élevé')
            return round(v, 2)
        return v


class MenuItemResponse(MenuItemBase):
    """Schema de réponse pour MenuItem"""
    id: int
    restaurant_id: int
    is_available: bool
    image_url: Optional[str] = None
    order_count: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class MenuListResponse(BaseModel):
    """Schema pour liste paginée d'items de menu"""
    total: int
    skip: int
    limit: int
    items: List[MenuItemResponse]