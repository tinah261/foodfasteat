"""
Modèle Restaurant
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Restaurant:
    """Modèle restaurant"""
    
    id: int
    name: str
    address: str
    city: str
    latitude: float
    longitude: float
    phone: str
    cuisine_type: Optional[str] = None
    description: Optional[str] = None
    postal_code: Optional[str] = None
    email: Optional[str] = None
    delivery_fee: float = 2.5
    minimum_order: float = 10.0
    average_delivery_time: int = 30
    is_open: bool = True
    is_active: bool = True
    average_rating: float = 0.0
    total_ratings: int = 0
    logo_url: Optional[str] = None
    cover_url: Optional[str] = None
    created_at: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Restaurant':
        """Crée une instance depuis un dictionnaire"""
        return cls(
            id=data.get('id'),
            name=data.get('name'),
            address=data.get('address'),
            city=data.get('city'),
            latitude=data.get('latitude'),
            longitude=data.get('longitude'),
            phone=data.get('phone'),
            cuisine_type=data.get('cuisine_type'),
            description=data.get('description'),
            postal_code=data.get('postal_code'),
            email=data.get('email'),
            delivery_fee=data.get('delivery_fee', 2.5),
            minimum_order=data.get('minimum_order', 10.0),
            average_delivery_time=data.get('average_delivery_time', 30),
            is_open=data.get('is_open', True),
            is_active=data.get('is_active', True),
            average_rating=data.get('average_rating', 0.0),
            total_ratings=data.get('total_ratings', 0),
            logo_url=data.get('logo_url'),
            cover_url=data.get('cover_url'),
            created_at=data.get('created_at')
        )
    
    def to_dict(self) -> dict:
        """Convertit en dictionnaire"""
        return {
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'city': self.city,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'phone': self.phone,
            'cuisine_type': self.cuisine_type,
            'description': self.description,
            'postal_code': self.postal_code,
            'email': self.email,
            'delivery_fee': self.delivery_fee,
            'minimum_order': self.minimum_order,
            'average_delivery_time': self.average_delivery_time,
            'is_open': self.is_open,
            'is_active': self.is_active,
            'average_rating': self.average_rating,
            'total_ratings': self.total_ratings,
            'logo_url': self.logo_url,
            'cover_url': self.cover_url,
            'created_at': self.created_at
        }
    
    @property
    def distance_from(self) -> Optional[float]:
        """Distance depuis la position actuelle (à calculer)"""
        # À implémenter avec la géolocalisation
        return None
    
    @property
    def rating_stars(self) -> str:
        """Retourne les étoiles de notation (★)"""
        full_stars = int(self.average_rating)
        half_star = 1 if (self.average_rating - full_stars) >= 0.5 else 0
        empty_stars = 5 - full_stars - half_star
        
        return '★' * full_stars + '☆' * half_star + '☆' * empty_stars
    
    @property
    def formatted_delivery_fee(self) -> str:
        """Frais de livraison formatés"""
        return f"{self.delivery_fee:.2f} €"
    
    @property
    def formatted_minimum_order(self) -> str:
        """Commande minimum formatée"""
        return f"{self.minimum_order:.2f} €"