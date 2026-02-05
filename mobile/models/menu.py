"""
Modèle MenuItem
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class MenuItem:
    """Modèle item de menu"""
    
    id: int
    restaurant_id: int
    name: str
    price: float
    description: Optional[str] = None
    category: Optional[str] = None
    is_available: bool = True
    is_vegetarian: bool = False
    is_vegan: bool = False
    is_gluten_free: bool = False
    calories: Optional[int] = None
    allergens: Optional[str] = None
    preparation_time: int = 15
    image_url: Optional[str] = None
    order_count: int = 0
    created_at: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'MenuItem':
        """Crée une instance depuis un dictionnaire"""
        return cls(
            id=data.get('id'),
            restaurant_id=data.get('restaurant_id'),
            name=data.get('name'),
            price=data.get('price'),
            description=data.get('description'),
            category=data.get('category'),
            is_available=data.get('is_available', True),
            is_vegetarian=data.get('is_vegetarian', False),
            is_vegan=data.get('is_vegan', False),
            is_gluten_free=data.get('is_gluten_free', False),
            calories=data.get('calories'),
            allergens=data.get('allergens'),
            preparation_time=data.get('preparation_time', 15),
            image_url=data.get('image_url'),
            order_count=data.get('order_count', 0),
            created_at=data.get('created_at')
        )
    
    def to_dict(self) -> dict:
        """Convertit en dictionnaire"""
        return {
            'id': self.id,
            'restaurant_id': self.restaurant_id,
            'name': self.name,
            'price': self.price,
            'description': self.description,
            'category': self.category,
            'is_available': self.is_available,
            'is_vegetarian': self.is_vegetarian,
            'is_vegan': self.is_vegan,
            'is_gluten_free': self.is_gluten_free,
            'calories': self.calories,
            'allergens': self.allergens,
            'preparation_time': self.preparation_time,
            'image_url': self.image_url,
            'order_count': self.order_count,
            'created_at': self.created_at
        }
    
    @property
    def formatted_price(self) -> str:
        """Prix formaté"""
        return f"{self.price:.2f} €"
    
    @property
    def dietary_info(self) -> list:
        """Informations diététiques"""
        info = []
        if self.is_vegetarian:
            info.append('Végétarien')
        if self.is_vegan:
            info.append('Vegan')
        if self.is_gluten_free:
            info.append('Sans gluten')
        return info
    
    @property
    def dietary_icons(self) -> str:
        """Icônes diététiques"""
        icons = []
        if self.is_vegetarian:
            icons.append('🥬')
        if self.is_vegan:
            icons.append('🌱')
        if self.is_gluten_free:
            icons.append('🌾')
        return ' '.join(icons)