"""
Modèle Rating
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Rating:
    """Modèle évaluation"""
    
    id: int
    customer_id: int
    order_id: int
    restaurant_id: int
    overall_rating: float
    created_at: str
    courier_id: Optional[int] = None
    restaurant_rating: Optional[float] = None
    food_quality_rating: Optional[float] = None
    courier_rating: Optional[float] = None
    delivery_time_rating: Optional[float] = None
    comment: Optional[str] = None
    restaurant_comment: Optional[str] = None
    courier_comment: Optional[str] = None
    packaging_quality: Optional[int] = None
    temperature_appropriate: Optional[bool] = None
    order_accuracy: Optional[bool] = None
    updated_at: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Rating':
        """Crée une instance depuis un dictionnaire"""
        return cls(
            id=data.get('id'),
            customer_id=data.get('customer_id'),
            order_id=data.get('order_id'),
            restaurant_id=data.get('restaurant_id'),
            courier_id=data.get('courier_id'),
            overall_rating=data.get('overall_rating'),
            restaurant_rating=data.get('restaurant_rating'),
            food_quality_rating=data.get('food_quality_rating'),
            courier_rating=data.get('courier_rating'),
            delivery_time_rating=data.get('delivery_time_rating'),
            comment=data.get('comment'),
            restaurant_comment=data.get('restaurant_comment'),
            courier_comment=data.get('courier_comment'),
            packaging_quality=data.get('packaging_quality'),
            temperature_appropriate=data.get('temperature_appropriate'),
            order_accuracy=data.get('order_accuracy'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )
    
    def to_dict(self) -> dict:
        """Convertit en dictionnaire"""
        return {
            'id': self.id,
            'customer_id': self.customer_id,
            'order_id': self.order_id,
            'restaurant_id': self.restaurant_id,
            'courier_id': self.courier_id,
            'overall_rating': self.overall_rating,
            'restaurant_rating': self.restaurant_rating,
            'food_quality_rating': self.food_quality_rating,
            'courier_rating': self.courier_rating,
            'delivery_time_rating': self.delivery_time_rating,
            'comment': self.comment,
            'restaurant_comment': self.restaurant_comment,
            'courier_comment': self.courier_comment,
            'packaging_quality': self.packaging_quality,
            'temperature_appropriate': self.temperature_appropriate,
            'order_accuracy': self.order_accuracy,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @property
    def overall_stars(self) -> str:
        """Étoiles de la note globale"""
        return self._stars_from_rating(self.overall_rating)
    
    @property
    def restaurant_stars(self) -> str:
        """Étoiles du restaurant"""
        if self.restaurant_rating:
            return self._stars_from_rating(self.restaurant_rating)
        return ''
    
    @property
    def courier_stars(self) -> str:
        """Étoiles du livreur"""
        if self.courier_rating:
            return self._stars_from_rating(self.courier_rating)
        return ''
    
    def _stars_from_rating(self, rating: float) -> str:
        """Convertit une note en étoiles"""
        full_stars = int(rating)
        half_star = 1 if (rating - full_stars) >= 0.5 else 0
        empty_stars = 5 - full_stars - half_star
        
        return '★' * full_stars + '☆' * half_star + '☆' * empty_stars