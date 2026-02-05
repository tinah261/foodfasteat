"""
Modèle Courier
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Courier:
    """Modèle livreur"""
    
    id: int
    user_id: int
    first_name: str
    last_name: str
    vehicle_type: str
    status: str = 'offline'
    is_available: bool = False
    is_active: bool = True
    vehicle_model: Optional[str] = None
    vehicle_plate_number: Optional[str] = None
    driver_license_number: Optional[str] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    current_latitude: Optional[float] = None
    current_longitude: Optional[float] = None
    last_location_update: Optional[str] = None
    max_delivery_distance: float = 10.0
    total_deliveries: int = 0
    successful_deliveries: int = 0
    cancelled_deliveries: int = 0
    average_rating: float = 0.0
    total_ratings: int = 0
    total_earnings: float = 0.0
    created_at: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Courier':
        """Crée une instance depuis un dictionnaire"""
        return cls(
            id=data.get('id'),
            user_id=data.get('user_id'),
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            vehicle_type=data.get('vehicle_type'),
            vehicle_model=data.get('vehicle_model'),
            vehicle_plate_number=data.get('vehicle_plate_number'),
            driver_license_number=data.get('driver_license_number'),
            emergency_contact_name=data.get('emergency_contact_name'),
            emergency_contact_phone=data.get('emergency_contact_phone'),
            current_latitude=data.get('current_latitude'),
            current_longitude=data.get('current_longitude'),
            last_location_update=data.get('last_location_update'),
            status=data.get('status', 'offline'),
            is_available=data.get('is_available', False),
            is_active=data.get('is_active', True),
            max_delivery_distance=data.get('max_delivery_distance', 10.0),
            total_deliveries=data.get('total_deliveries', 0),
            successful_deliveries=data.get('successful_deliveries', 0),
            cancelled_deliveries=data.get('cancelled_deliveries', 0),
            average_rating=data.get('average_rating', 0.0),
            total_ratings=data.get('total_ratings', 0),
            total_earnings=data.get('total_earnings', 0.0),
            created_at=data.get('created_at')
        )
    
    def to_dict(self) -> dict:
        """Convertit en dictionnaire"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'vehicle_type': self.vehicle_type,
            'vehicle_model': self.vehicle_model,
            'vehicle_plate_number': self.vehicle_plate_number,
            'driver_license_number': self.driver_license_number,
            'emergency_contact_name': self.emergency_contact_name,
            'emergency_contact_phone': self.emergency_contact_phone,
            'current_latitude': self.current_latitude,
            'current_longitude': self.current_longitude,
            'last_location_update': self.last_location_update,
            'status': self.status,
            'is_available': self.is_available,
            'is_active': self.is_active,
            'max_delivery_distance': self.max_delivery_distance,
            'total_deliveries': self.total_deliveries,
            'successful_deliveries': self.successful_deliveries,
            'cancelled_deliveries': self.cancelled_deliveries,
            'average_rating': self.average_rating,
            'total_ratings': self.total_ratings,
            'total_earnings': self.total_earnings,
            'created_at': self.created_at
        }
    
    @property
    def full_name(self) -> str:
        """Nom complet"""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def success_rate(self) -> float:
        """Taux de réussite"""
        if self.total_deliveries == 0:
            return 0.0
        return (self.successful_deliveries / self.total_deliveries) * 100
    
    @property
    def formatted_earnings(self) -> str:
        """Revenus formatés"""
        return f"{self.total_earnings:.2f} €"
    
    @property
    def rating_stars(self) -> str:
        """Étoiles de notation"""
        full_stars = int(self.average_rating)
        half_star = 1 if (self.average_rating - full_stars) >= 0.5 else 0
        empty_stars = 5 - full_stars - half_star
        
        return '★' * full_stars + '☆' * half_star + '☆' * empty_stars