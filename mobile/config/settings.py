"""
Configuration de l'application mobile
"""
import os


class Settings:
    """Configuration centralisée"""
    
    # API Backend
    # Changez cette URL selon votre environnement
    API_BASE_URL = os.environ.get(
        'API_BASE_URL', 
        # 'http://10.0.2.2:8000'  # Pour émulateur Android (localhost sur PC)
        # 'http://192.168.1.100:8000'  # Pour téléphone réel (IP de votre PC)
        'http://localhost:8000'  # Pour iOS simulator
    )
    
    # WebSocket
    WS_URL =  'ws://localhost:8765/ws'
    
    
    # Timeouts
    REQUEST_TIMEOUT = 30  # secondes
    CONNECTION_TIMEOUT = 10  # secondes
    
    # Stockage local
    TOKEN_KEY = 'auth_token'
    USER_DATA_KEY = 'user_data'
    
    # Carte
    DEFAULT_LATITUDE = -18.8792
    DEFAULT_LONGITUDE = 47.5079
    DEFAULT_ZOOM = 15
    
    # Couleurs (theme)
    PRIMARY_COLOR = (0.2, 0.6, 1, 1)  # Bleu
    SECONDARY_COLOR = (1, 0.5, 0, 1)  # Orange
    SUCCESS_COLOR = (0.2, 0.8, 0.2, 1)  # Vert
    ERROR_COLOR = (1, 0.2, 0.2, 1)  # Rouge
    
    # Pagination
    DEFAULT_PAGE_SIZE = 20
    
    # Images par défaut
    DEFAULT_RESTAURANT_IMAGE = 'assets/images/restaurant_placeholder.png'
    DEFAULT_FOOD_IMAGE = 'assets/images/food_placeholder.png'
    DEFAULT_AVATAR_IMAGE = 'assets/images/avatar_placeholder.png'


# Instance globale
settings = Settings()