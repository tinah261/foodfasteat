"""
Service de gestion des commandes
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.order import Order, OrderItem, OrderStatus, PaymentStatus
from app.models.menu import MenuItem
from app.models.restaurant import Restaurant
from app.services.distance_calculator import DistanceCalculator
from app.services.courier_assignment import (
    assign_courier_to_order,
    release_courier,
    find_best_courier
)

from app.config import settings


class OrderService:
    """Service pour la gestion des commandes"""
    
    @staticmethod
    def calculate_order_totals(
        items: List[MenuItem],
        quantities: List[int],
        delivery_fee: float,
        discount: float = 0.0
    ) -> dict:
        """
        Calcule les totaux d'une commande
        
        Args:
            items: Liste des items du menu
            quantities: Quantités correspondantes
            delivery_fee: Frais de livraison
            discount: Réduction
            
        Returns:
            Dictionnaire avec subtotal, tax, total
        """
        # Calculer le sous-total
        subtotal = sum(
            item.price * qty
            for item, qty in zip(items, quantities)
        )
        
        # Calculer la taxe
        tax = round(subtotal * settings.TAX_RATE, 2)
        
        # Calculer le total
        total = round(subtotal + delivery_fee + tax - discount, 2)
        
        return {
            "subtotal": subtotal,
            "tax": tax,
            "total": total
        }
    
    @staticmethod
    def validate_order_items(
        db: Session,
        restaurant_id: int,
        item_ids: List[int]
    ) -> tuple[bool, str, List[MenuItem]]:
        """
        Valide les items d'une commande
        
        Args:
            db: Session de base de données
            restaurant_id: ID du restaurant
            item_ids: Liste des IDs des items
            
        Returns:
            Tuple (valid, error_message, items)
        """
        items = []
        
        for item_id in item_ids:
            item = db.query(MenuItem).filter(
                MenuItem.id == item_id,
                MenuItem.restaurant_id == restaurant_id,
                MenuItem.deleted_at.is_(None)
            ).first()
            
            if not item:
                return False, f"Menu item {item_id} not found", []
            
            if not item.is_available:
                return False, f"Menu item '{item.name}' is unavailable", []
            
            items.append(item)
        
        return True, "", items
    
    @staticmethod
    def update_order_status(
        db: Session,
        order: Order,
        new_status: OrderStatus
    ) -> Order:
        """
        Met à jour le statut d'une commande avec gestion des timestamps
        
        Args:
            db: Session de base de données
            order: Commande à mettre à jour
            new_status: Nouveau statut
            
        Returns:
            Commande mise à jour
        """
        order.status = new_status
        
        # Mettre à jour les timestamps
        now = datetime.utcnow()
        
        if new_status == OrderStatus.CONFIRMED:
            order.confirmed_at = now
            # Assigner automatiquement un livreur
            CourierAssignmentService.auto_assign_courier(db, order.id)
        
        elif new_status == OrderStatus.READY:
            order.prepared_at = now
        
        elif new_status == OrderStatus.PICKED_UP:
            order.picked_up_at = now
        
        elif new_status == OrderStatus.DELIVERED:
            order.delivered_at = now
            order.payment_status = PaymentStatus.PAID
            
            # Libérer le livreur
            if order.courier_id:
                CourierAssignmentService.release_courier(db, order.courier_id)
        
        elif new_status == OrderStatus.CANCELLED:
            order.cancelled_at = now
            
            # Libérer le livreur si assigné
            if order.courier_id:
                CourierAssignmentService.release_courier(db, order.courier_id)
        
        db.commit()
        db.refresh(order)
        
        return order
    
    @staticmethod
    def can_update_status(
        current_status: OrderStatus,
        new_status: OrderStatus
    ) -> bool:
        """
        Vérifie si une transition de statut est valide
        
        Args:
            current_status: Statut actuel
            new_status: Nouveau statut souhaité
            
        Returns:
            True si la transition est valide
        """
        # Définir les transitions valides
        valid_transitions = {
            OrderStatus.PENDING: [OrderStatus.CONFIRMED, OrderStatus.CANCELLED],
            OrderStatus.CONFIRMED: [OrderStatus.PREPARING, OrderStatus.CANCELLED],
            OrderStatus.PREPARING: [OrderStatus.READY, OrderStatus.CANCELLED],
            OrderStatus.READY: [OrderStatus.PICKED_UP, OrderStatus.CANCELLED],
            OrderStatus.PICKED_UP: [OrderStatus.DELIVERING],
            OrderStatus.DELIVERING: [OrderStatus.DELIVERED],
            OrderStatus.DELIVERED: [],  # État final
            OrderStatus.CANCELLED: []   # État final
        }
        
        return new_status in valid_transitions.get(current_status, [])
    
    @staticmethod
    def get_order_summary(order: Order) -> dict:
        """
        Génère un résumé de la commande
        
        Args:
            order: Commande
            
        Returns:
            Dictionnaire avec le résumé
        """
        return {
            "order_number": order.order_number,
            "status": order.status.value,
            "total_items": len(order.items),
            "subtotal": order.subtotal,
            "delivery_fee": order.delivery_fee,
            "tax": order.tax,
            "discount": order.discount,
            "total": order.total_price,
            "delivery_distance_km": order.delivery_distance_km,
            "estimated_delivery_time": order.estimated_delivery_time,
            "created_at": order.created_at.isoformat(),
            "payment_method": order.payment_method.value,
            "payment_status": order.payment_status.value
        }