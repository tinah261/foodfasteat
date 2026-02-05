"""
Serveur WebSocket avec Tornado pour le suivi en temps réel
"""
import tornado.ioloop
import tornado.web
import tornado.websocket
import json
import logging
from typing import Set, Dict
from datetime import datetime

from app.websocket.manager import ConnectionManager
from app.core.security import decode_token

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebSocketHandler(tornado.websocket.WebSocketHandler):
    """Handler pour les connexions WebSocket"""
    
    # Manager partagé entre tous les handlers
    manager = ConnectionManager()
    
    def initialize(self):
        """Initialisation du handler"""
        self.user_id = None
        self.role = None
    
    def check_origin(self, origin):
        """Autorise les connexions cross-origin"""
        # En production, limiter aux origines autorisées
        return True
    
    def open(self):
        """Appelé quand une nouvelle connexion WebSocket est établie"""
        logger.info("New WebSocket connection attempt")
        
        # L'authentification se fait via le premier message
        self.write_message(json.dumps({
            "type": "connection_established",
            "message": "Please authenticate by sending your token",
            "timestamp": datetime.utcnow().isoformat()
        }))
    
    def on_message(self, message):
        """Appelé quand un message est reçu"""
        try:
            data = json.loads(message)
            msg_type = data.get("type")
            
            if msg_type == "authenticate":
                self._handle_authentication(data)
            
            elif msg_type == "subscribe":
                self._handle_subscription(data)
            
            elif msg_type == "unsubscribe":
                self._handle_unsubscription(data)
            
            elif msg_type == "ping":
                self._handle_ping()
            
            elif msg_type == "courier_location":
                self._handle_courier_location(data)
            
            else:
                self.send_error("Unknown message type")
        
        except json.JSONDecodeError:
            self.send_error("Invalid JSON")
        except Exception as e:
            logger.error(f"Error handling message: {e}")
            self.send_error(str(e))
    
    def on_close(self):
        """Appelé quand la connexion est fermée"""
        if self.user_id:
            self.manager.disconnect(self.user_id, self)
            logger.info(f"User {self.user_id} disconnected")
    
    def _handle_authentication(self, data):
        """Gère l'authentification via token JWT"""
        token = data.get("token")
        
        if not token:
            self.send_error("Token required")
            return
        
        # Décoder le token
        payload = decode_token(token)
        
        if not payload:
            self.send_error("Invalid token")
            self.close()
            return
        
        # Extraire les informations utilisateur
        self.user_id = int(payload.get("sub"))
        self.role = payload.get("role")
        
        # Enregistrer la connexion
        self.manager.connect(self.user_id, self.role, self)
        
        logger.info(f"User {self.user_id} ({self.role}) authenticated")
        
        # Confirmer l'authentification
        self.write_message(json.dumps({
            "type": "authenticated",
            "user_id": self.user_id,
            "role": self.role,
            "timestamp": datetime.utcnow().isoformat()
        }))
    
    def _handle_subscription(self, data):
        """Gère l'abonnement à un canal"""
        if not self.user_id:
            self.send_error("Not authenticated")
            return
        
        channel = data.get("channel")
        
        if not channel:
            self.send_error("Channel required")
            return
        
        self.manager.subscribe(self.user_id, channel)
        
        self.write_message(json.dumps({
            "type": "subscribed",
            "channel": channel,
            "timestamp": datetime.utcnow().isoformat()
        }))
    
    def _handle_unsubscription(self, data):
        """Gère la désinscription d'un canal"""
        if not self.user_id:
            self.send_error("Not authenticated")
            return
        
        channel = data.get("channel")
        
        if not channel:
            self.send_error("Channel required")
            return
        
        self.manager.unsubscribe(self.user_id, channel)
        
        self.write_message(json.dumps({
            "type": "unsubscribed",
            "channel": channel,
            "timestamp": datetime.utcnow().isoformat()
        }))
    
    def _handle_ping(self):
        """Gère les ping pour garder la connexion active"""
        self.write_message(json.dumps({
            "type": "pong",
            "timestamp": datetime.utcnow().isoformat()
        }))
    
    def _handle_courier_location(self, data):
        """Gère les mises à jour de position des livreurs"""
        if not self.user_id or self.role != "courier":
            self.send_error("Not authorized")
            return
        
        latitude = data.get("latitude")
        longitude = data.get("longitude")
        
        if latitude is None or longitude is None:
            self.send_error("Latitude and longitude required")
            return
        
        # Broadcast la position aux clients qui suivent ce livreur
        self.manager.broadcast_courier_location(
            self.user_id,
            latitude,
            longitude
        )
    
    def send_error(self, message: str):
        """Envoie un message d'erreur"""
        self.write_message(json.dumps({
            "type": "error",
            "message": message,
            "timestamp": datetime.utcnow().isoformat()
        }))


def make_app():
    """Crée l'application Tornado"""
    return tornado.web.Application([
        (r"/ws", WebSocketHandler),
    ])


def start_websocket_server(port: int = 8765, host: str = "0.0.0.0"):
    """
    Démarre le serveur WebSocket
    
    Args:
        port: Port du serveur
        host: Host du serveur
    """
    app = make_app()
    app.listen(port, address=host)
    
    logger.info(f"🚀 WebSocket server started on ws://{host}:{port}/ws")
    
    try:
        tornado.ioloop.IOLoop.current().start()
    except KeyboardInterrupt:
        logger.info("WebSocket server stopped")


if __name__ == "__main__":
    from app.config import settings
    start_websocket_server(
        port=settings.WEBSOCKET_PORT,
        host=settings.WEBSOCKET_HOST
    )