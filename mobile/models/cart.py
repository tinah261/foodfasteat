"""
Modèle Cart (panier local)
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional


@dataclass
class CartItem:
    """Item dans le panier"""
    
    menu_item_id: int
    name: str
    price: float
    quantity: int = 1
    customizations: Optional[Dict[str, Any]] = None
    special_instructions: Optional[str] = None
    
    @property
    def subtotal(self) -> float:
        """Sous-total de l'item"""
        return self.price * self.quantity
    
    @property
    def formatted_subtotal(self) -> str:
        """Sous-total formaté"""
        return f"{self.subtotal:.2f} €"


@dataclass
class Cart:
    """Panier de commande"""
    
    restaurant_id: Optional[int] = None
    restaurant_name: Optional[str] = None
    items: List[CartItem] = field(default_factory=list)
    
    def add_item(self, menu_item_id: int, name: str, price: float, 
                 quantity: int = 1, customizations: Optional[Dict] = None,
                 special_instructions: Optional[str] = None):
        """Ajoute un item au panier"""
        # Vérifier si l'item existe déjà
        for item in self.items:
            if (item.menu_item_id == menu_item_id and 
                item.customizations == customizations and 
                item.special_instructions == special_instructions):
                # Augmenter la quantité
                item.quantity += quantity
                return
        
        # Nouvel item
        cart_item = CartItem(
            menu_item_id=menu_item_id,
            name=name,
            price=price,
            quantity=quantity,
            customizations=customizations,
            special_instructions=special_instructions
        )
        self.items.append(cart_item)
    
    def remove_item(self, index: int):
        """Supprime un item du panier"""
        if 0 <= index < len(self.items):
            self.items.pop(index)
    
    def update_quantity(self, index: int, quantity: int):
        """Met à jour la quantité d'un item"""
        if 0 <= index < len(self.items):
            if quantity <= 0:
                self.remove_item(index)
            else:
                self.items[index].quantity = quantity
    
    def clear(self):
        """Vide le panier"""
        self.items.clear()
        self.restaurant_id = None
        self.restaurant_name = None
    
    @property
    def subtotal(self) -> float:
        """Sous-total du panier"""
        return sum(item.subtotal for item in self.items)
    
    @property
    def total_items(self) -> int:
        """Nombre total d'items"""
        return sum(item.quantity for item in self.items)
    
    @property
    def is_empty(self) -> bool:
        """Panier vide"""
        return len(self.items) == 0
    
    @property
    def formatted_subtotal(self) -> str:
        """Sous-total formaté"""
        return f"{self.subtotal:.2f} €"
    
    def to_order_items(self) -> List[Dict]:
        """Convertit en format pour créer une commande"""
        return [
            {
                'menu_item_id': item.menu_item_id,
                'quantity': item.quantity,
                'customizations': item.customizations,
                'special_instructions': item.special_instructions
            }
            for item in self.items
        ]