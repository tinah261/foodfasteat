"""
Handlers pour les événements WebSocket
"""
import logging
from typing import Dict, Any
from datetime import datetime

from app.websocket.manager import ConnectionManager

logger = logging.getLogger(__name__)


class WebSocketEventHandler:
    """Gère les événements WebSocket pour les commandes"""
    
    def __init__(self, manager: ConnectionManager):
        self.manager = manager
    
    def on_order_created(self, order_id: int, order_data: Dict[str, Any]):
        """
        Événement : Commande créée
        
        Args:
            order_id: ID de la commande
            order_data: Données de la commande
        """
        logger.info(f"Order {order_id} created, broadcasting...")
        
        # Notifier le client
        customer_id = order_data.get("customer_id")
        if customer_id:
            self.manager.send_personal_message(customer_id, {
                "type": "order_created",
                "order_id": order_id,
                "data": order_data
            })
        
        # Notifier le restaurant
        restaurant_id = order_data.get("restaurant_id")
        if restaurant_id:
            self.manager.notify_new_order(restaurant_id, order_data)
    
    def on_order_status_changed(
        self,
        order_id: int,
        new_status: str,
        order_data: Dict[str, Any]
    ):
        """
        Événement : Statut de commande changé
        
        Args:
            order_id: ID de la commande
            new_status: Nouveau statut
            order_data: Données de la commande
        """
        logger.info(f"Order {order_id} status changed to {new_status}")
        
        # Broadcast à tous les abonnés de cette commande
        self.manager.broadcast_order_update(order_id, {
            "status": new_status,
            **order_data
        })
        
        # Notifier le client
        customer_id = order_data.get("customer_id")
        if customer_id:
            self.manager.send_personal_message(customer_id, {
                "type": "order_status_changed",
                "order_id": order_id,
                "status": new_status,
                "data": order_data
            })
    
    def on_courier_assigned(
        self,
        order_id: int,
        courier_id: int,
        courier_data: Dict[str, Any]
    ):
        """
        Événement : Livreur assigné
        
        Args:
            order_id: ID de la commande
            courier_id: ID du livreur
            courier_data: Données du livreur
        """
        logger.info(f"Courier {courier_id} assigned to order {order_id}")
        
        # Notifier le livreur
        self.manager.send_personal_message(courier_id, {
            "type": "order_assigned",
            "order_id": order_id
        })
        
        # Broadcast la mise à jour
        self.manager.broadcast_order_update(order_id, {
            "courier_id": courier_id,
            "courier": courier_data
        })
    
    def on_courier_location_updated(
        self,
        courier_id: int,
        latitude: float,
        longitude: float
    ):
        """
        Événement : Position du livreur mise à jour
        
        Args:
            courier_id: ID du livreur
            latitude: Latitude
            longitude: Longitude
        """
        self.manager.broadcast_courier_location(courier_id, latitude, longitude)


# Instance globale du manager
websocket_manager = ConnectionManager()

# Instance globale du handler
websocket_handler = WebSocketEventHandler(websocket_manager)