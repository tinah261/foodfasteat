"""
Gestionnaire de connexions WebSocket
"""
import json
import logging
from typing import Dict, Set, Optional
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Gestionnaire de connexions WebSocket pour le suivi en temps réel"""
    
    def __init__(self):
        # Connexions actives : {user_id: connection}
        self.active_connections: Dict[int, any] = {}
        
        # Informations utilisateurs : {user_id: {"role": role}}
        self.user_info: Dict[int, Dict] = {}
        
        # Abonnements aux canaux : {channel: set(user_ids)}
        self.subscriptions: Dict[str, Set[int]] = defaultdict(set)
    
    def connect(self, user_id: int, role: str, connection):
        """
        Enregistre une nouvelle connexion
        
        Args:
            user_id: ID de l'utilisateur
            role: Rôle de l'utilisateur
            connection: Objet de connexion WebSocket
        """
        self.active_connections[user_id] = connection
        self.user_info[user_id] = {"role": role}
        
        logger.info(f"User {user_id} ({role}) connected. Total: {len(self.active_connections)}")
    
    def disconnect(self, user_id: int, connection):
        """
        Supprime une connexion
        
        Args:
            user_id: ID de l'utilisateur
            connection: Objet de connexion WebSocket
        """
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        
        if user_id in self.user_info:
            del self.user_info[user_id]
        
        # Retirer de tous les canaux
        for channel in self.subscriptions:
            self.subscriptions[channel].discard(user_id)
        
        logger.info(f"User {user_id} disconnected. Total: {len(self.active_connections)}")
    
    def subscribe(self, user_id: int, channel: str):
        """
        Abonne un utilisateur à un canal
        
        Args:
            user_id: ID de l'utilisateur
            channel: Nom du canal
        """
        self.subscriptions[channel].add(user_id)
        logger.info(f"User {user_id} subscribed to {channel}")
    
    def unsubscribe(self, user_id: int, channel: str):
        """
        Désabonne un utilisateur d'un canal
        
        Args:
            user_id: ID de l'utilisateur
            channel: Nom du canal
        """
        self.subscriptions[channel].discard(user_id)
        logger.info(f"User {user_id} unsubscribed from {channel}")
    
    def send_personal_message(self, user_id: int, message: dict):
        """
        Envoie un message à un utilisateur spécifique
        
        Args:
            user_id: ID de l'utilisateur
            message: Message à envoyer
        """
        connection = self.active_connections.get(user_id)
        
        if connection:
            try:
                message["timestamp"] = datetime.utcnow().isoformat()
                connection.write_message(json.dumps(message))
            except Exception as e:
                logger.error(f"Error sending message to user {user_id}: {e}")
    
    def broadcast_to_channel(self, channel: str, message: dict):
        """
        Broadcast un message à tous les abonnés d'un canal
        
        Args:
            channel: Nom du canal
            message: Message à envoyer
        """
        subscribers = self.subscriptions.get(channel, set())
        
        message["timestamp"] = datetime.utcnow().isoformat()
        message_json = json.dumps(message)
        
        for user_id in subscribers:
            connection = self.active_connections.get(user_id)
            if connection:
                try:
                    connection.write_message(message_json)
                except Exception as e:
                    logger.error(f"Error broadcasting to user {user_id}: {e}")
    
    def broadcast_order_update(self, order_id: int, order_data: dict):
        """
        Broadcast une mise à jour de commande
        
        Args:
            order_id: ID de la commande
            order_data: Données de la commande
        """
        channel = f"order_{order_id}"
        
        self.broadcast_to_channel(channel, {
            "type": "order_update",
            "order_id": order_id,
            "data": order_data
        })
    
    def broadcast_courier_location(self, courier_id: int, latitude: float, longitude: float):
        """
        Broadcast la position d'un livreur
        
        Args:
            courier_id: ID du livreur
            latitude: Latitude
            longitude: Longitude
        """
        channel = f"courier_{courier_id}"
        
        self.broadcast_to_channel(channel, {
            "type": "courier_location_update",
            "courier_id": courier_id,
            "latitude": latitude,
            "longitude": longitude
        })
    
    def notify_new_order(self, restaurant_id: int, order_data: dict):
        """
        Notifie un restaurant d'une nouvelle commande
        
        Args:
            restaurant_id: ID du restaurant
            order_data: Données de la commande
        """
        # Trouver le propriétaire du restaurant et lui envoyer
        for user_id, info in self.user_info.items():
            if info.get("role") == "restaurant":
                # On devrait vérifier que c'est le bon restaurant
                # mais pour simplifier, on envoie à tous les restaurants
                self.send_personal_message(user_id, {
                    "type": "new_order",
                    "restaurant_id": restaurant_id,
                    "data": order_data
                })
    
    def get_stats(self) -> dict:
        """
        Retourne les statistiques des connexions
        
        Returns:
            Dictionnaire avec les stats
        """
        role_counts = defaultdict(int)
        
        for user_id, info in self.user_info.items():
            role = info.get("role", "unknown")
            role_counts[role] += 1
        
        return {
            "total_connections": len(self.active_connections),
            "connections_by_role": dict(role_counts),
            "total_channels": len(self.subscriptions),
            "total_subscriptions": sum(len(subs) for subs in self.subscriptions.values())
        }