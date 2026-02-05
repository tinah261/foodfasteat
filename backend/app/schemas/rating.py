"""
Schemas pour Rating
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime


class RatingBase(BaseModel):
    """Schema de base pour Rating"""
    overall_rating: float = Field(..., ge=1, le=5)
    restaurant_rating: Optional[float] = Field(None, ge=1, le=5)
    food_quality_rating: Optional[float] = Field(None, ge=1, le=5)
    courier_rating: Optional[float] = Field(None, ge=1, le=5)
    delivery_time_rating: Optional[float] = Field(None, ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=1000)
    restaurant_comment: Optional[str] = Field(None, max_length=500)
    courier_comment: Optional[str] = Field(None, max_length=500)
    packaging_quality: Optional[int] = Field(None, ge=1, le=5)
    temperature_appropriate: Optional[bool] = None
    order_accuracy: Optional[bool] = None
    
    @validator('overall_rating', 'restaurant_rating', 'food_quality_rating', 
               'courier_rating', 'delivery_time_rating')
    def validate_rating(cls, v):
        """Valide que les notes sont entre 1 et 5"""
        if v is not None:
            if v < 1 or v > 5:
                raise ValueError('La note doit être entre 1 et 5')
            # Arrondir à 0.5 près
            return round(v * 2) / 2
        return v


class RatingCreate(RatingBase):
    """Schema pour création d'évaluation"""
    order_id: int


class RatingUpdate(BaseModel):
    """Schema pour mise à jour d'évaluation"""
    overall_rating: Optional[float] = Field(None, ge=1, le=5)
    restaurant_rating: Optional[float] = Field(None, ge=1, le=5)
    food_quality_rating: Optional[float] = Field(None, ge=1, le=5)
    courier_rating: Optional[float] = Field(None, ge=1, le=5)
    delivery_time_rating: Optional[float] = Field(None, ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=1000)
    restaurant_comment: Optional[str] = Field(None, max_length=500)
    courier_comment: Optional[str] = Field(None, max_length=500)
    packaging_quality: Optional[int] = Field(None, ge=1, le=5)
    temperature_appropriate: Optional[bool] = None
    order_accuracy: Optional[bool] = None
    
    class Config:
        extra = "forbid"
    
    @validator('overall_rating', 'restaurant_rating', 'food_quality_rating',
               'courier_rating', 'delivery_time_rating')
    def validate_rating(cls, v):
        if v is not None:
            if v < 1 or v > 5:
                raise ValueError('La note doit être entre 1 et 5')
            return round(v * 2) / 2
        return v


class RatingResponse(RatingBase):
    """Schema de réponse pour Rating"""
    id: int
    customer_id: int
    order_id: int
    restaurant_id: int
    courier_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class RatingListResponse(BaseModel):
    """Schema pour liste paginée d'évaluations"""
    total: int
    skip: int
    limit: int
    items: List[RatingResponse]