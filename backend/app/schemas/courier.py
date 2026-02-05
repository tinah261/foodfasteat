"""
Schemas pour Courier
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from app.models.courier import VehicleType, CourierStatus


class CourierBase(BaseModel):
    """Schema de base pour Courier"""
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    vehicle_type: VehicleType
    vehicle_model: Optional[str] = Field(None, max_length=100)
    vehicle_plate_number: Optional[str] = Field(None, max_length=50)
    driver_license_number: Optional[str] = Field(None, max_length=100)
    emergency_contact_name: Optional[str] = Field(None, max_length=255)
    emergency_contact_phone: Optional[str] = Field(None, pattern=r'^\+?[\d\s\-()]+$')
    max_delivery_distance: float = Field(default=10.0, ge=1, le=50)


class CourierCreate(CourierBase):
    """Schema pour création de profil courier"""
    pass


class CourierUpdate(BaseModel):
    """Schema pour mise à jour de profil courier"""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    vehicle_type: Optional[VehicleType] = None
    vehicle_model: Optional[str] = Field(None, max_length=100)
    vehicle_plate_number: Optional[str] = Field(None, max_length=50)
    driver_license_number: Optional[str] = Field(None, max_length=100)
    emergency_contact_name: Optional[str] = Field(None, max_length=255)
    emergency_contact_phone: Optional[str] = Field(None, pattern=r'^\+?[\d\s\-()]+$')
    max_delivery_distance: Optional[float] = Field(None, ge=1, le=50)
    
    class Config:
        extra = "forbid"


class CourierLocationUpdate(BaseModel):
    """Schema pour mise à jour de la position"""
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class CourierResponse(CourierBase):
    """Schema de réponse pour Courier"""
    id: int
    user_id: int
    current_latitude: Optional[float] = None
    current_longitude: Optional[float] = None
    last_location_update: Optional[datetime] = None
    status: CourierStatus
    is_available: bool
    is_active: bool
    total_deliveries: int
    successful_deliveries: int
    cancelled_deliveries: int
    average_rating: float
    total_ratings: int
    total_earnings: float
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class CourierListResponse(BaseModel):
    """Schema pour liste paginée de couriers"""
    total: int
    skip: int
    limit: int
    items: List[CourierResponse]