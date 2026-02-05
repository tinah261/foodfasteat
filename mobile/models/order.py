"""
Modèles Order et OrderItem
"""
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from config.constants import ORDER_STATUS_LABELS


@dataclass
class OrderItem:
    """Modèle item de commande"""
    
    id: int
    order_id: int
    menu_item_id: int
    name: str
    price: float
    quantity: int
    subtotal: float
    customizations: Optional[Dict[str, Any]] = None
    special_instructions: Optional[str] = None
    created_at: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'OrderItem':
        """Crée une instance depuis un dictionnaire"""
        return cls(
            id=data.get('id'),
            order_id=data.get('order_id'),
            menu_item_id=data.get('menu_item_id'),
            name=data.get('name'),
            price=data.get('price'),
            quantity=data.get('quantity'),
            subtotal=data.get('subtotal'),
            customizations=data.get('customizations'),
            special_instructions=data.get('special_instructions'),
            created_at=data.get('created_at')
        )
    
    def to_dict(self) -> dict:
        """Convertit en dictionnaire"""
        return {
            'id': self.id,
            'order_id': self.order_id,
            'menu_item_id': self.menu_item_id,
            'name': self.name,
            'price': self.price,
            'quantity': self.quantity,
            'subtotal': self.subtotal,
            'customizations': self.customizations,
            'special_instructions': self.special_instructions,
            'created_at': self.created_at
        }
    
    @property
    def formatted_price(self) -> str:
        """Prix unitaire formaté"""
        return f"{self.price:.2f} €"
    
    @property
    def formatted_subtotal(self) -> str:
        """Sous-total formaté"""
        return f"{self.subtotal:.2f} €"


@dataclass
class Order:
    """Modèle commande"""
    
    id: int
    order_number: str
    customer_id: int
    restaurant_id: int
    status: str
    delivery_address: str
    delivery_city: str
    delivery_latitude: float
    delivery_longitude: float
    delivery_distance_km: float
    estimated_delivery_time: int
    customer_phone: str
    subtotal: float
    delivery_fee: float
    tax: float
    discount: float
    total_price: float
    payment_method: str
    payment_status: str
    created_at: str
    items: List[OrderItem] = field(default_factory=list)
    courier_id: Optional[int] = None
    delivery_postal_code: Optional[str] = None
    customer_notes: Optional[str] = None
    confirmed_at: Optional[str] = None
    prepared_at: Optional[str] = None
    picked_up_at: Optional[str] = None
    delivered_at: Optional[str] = None
    cancelled_at: Optional[str] = None
    updated_at: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Order':
        """Crée une instance depuis un dictionnaire"""
        # Convertir les items
        items_data = data.get('items', [])
        items = [OrderItem.from_dict(item) for item in items_data]
        
        return cls(
            id=data.get('id'),
            order_number=data.get('order_number'),
            customer_id=data.get('customer_id'),
            restaurant_id=data.get('restaurant_id'),
            courier_id=data.get('courier_id'),
            status=data.get('status'),
            delivery_address=data.get('delivery_address'),
            delivery_city=data.get('delivery_city'),
            delivery_postal_code=data.get('delivery_postal_code'),
            delivery_latitude=data.get('delivery_latitude'),
            delivery_longitude=data.get('delivery_longitude'),
            delivery_distance_km=data.get('delivery_distance_km'),
            estimated_delivery_time=data.get('estimated_delivery_time'),
            customer_phone=data.get('customer_phone'),
            customer_notes=data.get('customer_notes'),
            subtotal=data.get('subtotal'),
            delivery_fee=data.get('delivery_fee'),
            tax=data.get('tax'),
            discount=data.get('discount'),
            total_price=data.get('total_price'),
            payment_method=data.get('payment_method'),
            payment_status=data.get('payment_status'),
            created_at=data.get('created_at'),
            confirmed_at=data.get('confirmed_at'),
            prepared_at=data.get('prepared_at'),
            picked_up_at=data.get('picked_up_at'),
            delivered_at=data.get('delivered_at'),
            cancelled_at=data.get('cancelled_at'),
            updated_at=data.get('updated_at'),
            items=items
        )
    
    def to_dict(self) -> dict:
        """Convertit en dictionnaire"""
        return {
            'id': self.id,
            'order_number': self.order_number,
            'customer_id': self.customer_id,
            'restaurant_id': self.restaurant_id,
            'courier_id': self.courier_id,
            'status': self.status,
            'delivery_address': self.delivery_address,
            'delivery_city': self.delivery_city,
            'delivery_postal_code': self.delivery_postal_code,
            'delivery_latitude': self.delivery_latitude,
            'delivery_longitude': self.delivery_longitude,
            'delivery_distance_km': self.delivery_distance_km,
            'estimated_delivery_time': self.estimated_delivery_time,
            'customer_phone': self.customer_phone,
            'customer_notes': self.customer_notes,
            'subtotal': self.subtotal,
            'delivery_fee': self.delivery_fee,
            'tax': self.tax,
            'discount': self.discount,
            'total_price': self.total_price,
            'payment_method': self.payment_method,
            'payment_status': self.payment_status,
            'created_at': self.created_at,
            'confirmed_at': self.confirmed_at,
            'prepared_at': self.prepared_at,
            'picked_up_at': self.picked_up_at,
            'delivered_at': self.delivered_at,
            'cancelled_at': self.cancelled_at,
            'updated_at': self.updated_at,
            'items': [item.to_dict() for item in self.items]
        }
    
    @property
    def status_label(self) -> str:
        """Label du statut en français"""
        return ORDER_STATUS_LABELS.get(self.status, self.status)
    
    @property
    def formatted_subtotal(self) -> str:
        """Sous-total formaté"""
        return f"{self.subtotal:.2f} €"
    
    @property
    def formatted_delivery_fee(self) -> str:
        """Frais de livraison formatés"""
        return f"{self.delivery_fee:.2f} €"
    
    @property
    def formatted_tax(self) -> str:
        """Taxes formatées"""
        return f"{self.tax:.2f} €"
    
    @property
    def formatted_discount(self) -> str:
        """Réduction formatée"""
        return f"{self.discount:.2f} €"
    
    @property
    def formatted_total(self) -> str:
        """Total formaté"""
        return f"{self.total_price:.2f} €"
    
    @property
    def formatted_distance(self) -> str:
        """Distance formatée"""
        if self.delivery_distance_km < 1:
            return f"{int(self.delivery_distance_km * 1000)} m"
        return f"{self.delivery_distance_km:.2f} km"
    
    @property
    def formatted_delivery_time(self) -> str:
        """Temps de livraison formaté"""
        if self.estimated_delivery_time < 60:
            return f"{self.estimated_delivery_time} min"
        hours = self.estimated_delivery_time // 60
        minutes = self.estimated_delivery_time % 60
        if minutes == 0:
            return f"{hours}h"
        return f"{hours}h{minutes:02d}"
    
    @property
    def total_items(self) -> int:
        """Nombre total d'items"""
        return sum(item.quantity for item in self.items)
    
    @property
    def can_cancel(self) -> bool:
        """Peut être annulée"""
        return self.status in ['pending', 'confirmed']
    
    @property
    def is_active(self) -> bool:
        """Commande active (non terminée)"""
        return self.status not in ['delivered', 'cancelled']