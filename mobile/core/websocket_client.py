"""
Client WebSocket pour les communications temps réel
"""
import websocket
import json
import threading
from kivy.logger import Logger
from config.settings import settings


class WebSocketClient:
    """Client WebSocket pour le temps réel"""
    
    def __init__(self):
        self.ws = None
        self.url = settings.WS_URL
        self.token = None
        self.is_connected = False
        self.on_message = None
        self.on_error = None
        self.on_close = None
        self.on_open = None
        self._thread = None
    
    def connect(self, token):
        """Connecte au serveur WebSocket"""
        self.token = token
        
        Logger.info(f"WebSocketClient: Connecting to {self.url}")
        
        # Créer une nouvelle connexion dans un thread séparé
        self._thread = threading.Thread(target=self._run)
        self._thread.daemon = True
        self._thread.start()
    
    def _run(self):
        """Exécute la connexion WebSocket dans un thread"""
        try:
            self.ws = websocket.WebSocketApp(
                self.url,
                on_message=self._on_message,
                on_error=self._on_error,
                on_close=self._on_close,
                on_open=self._on_open
            )
            
            self.ws.run_forever()
        except Exception as e:
            Logger.error(f"WebSocketClient: Error in run: {e}")
    
    def _on_open(self, ws):
        """Callback quand la connexion est établie"""
        Logger.info("WebSocketClient: Connection opened")
        self.is_connected = True
        
        # S'authentifier
        if self.token:
            self.send({
                'type': 'authenticate',
                'token': self.token
            })
        
        if self.on_open:
            self.on_open()
    
    def _on_message(self, ws, message):
        """Callback quand un message est reçu"""
        try:
            data = json.loads(message)
            Logger.info(f"WebSocketClient: Message received: {data.get('type')}")
            
            if self.on_message:
                self.on_message(data)
        except json.JSONDecodeError as e:
            Logger.error(f"WebSocketClient: Error decoding message: {e}")
    
    def _on_error(self, ws, error):
        """Callback quand une erreur survient"""
        Logger.error(f"WebSocketClient: Error: {error}")
        
        if self.on_error:
            self.on_error(error)
    
    def _on_close(self, ws, close_status_code, close_msg):
        """Callback quand la connexion se ferme"""
        Logger.info(f"WebSocketClient: Connection closed: {close_status_code} - {close_msg}")
        self.is_connected = False
        
        if self.on_close:
            self.on_close()
    
    def send(self, data):
        """Envoie un message au serveur"""
        if self.ws and self.is_connected:
            try:
                message = json.dumps(data)
                self.ws.send(message)
                Logger.info(f"WebSocketClient: Message sent: {data.get('type')}")
            except Exception as e:
                Logger.error(f"WebSocketClient: Error sending message: {e}")
        else:
            Logger.warning("WebSocketClient: Cannot send, not connected")
    
    def subscribe(self, channel):
        """S'abonne à un canal"""
        self.send({
            'type': 'subscribe',
            'channel': channel
        })
    
    def unsubscribe(self, channel):
        """Se désabonne d'un canal"""
        self.send({
            'type': 'unsubscribe',
            'channel': channel
        })
    
    def disconnect(self):
        """Déconnecte du serveur"""
        Logger.info("WebSocketClient: Disconnecting...")
        
        if self.ws:
            self.ws.close()
            self.is_connected = False