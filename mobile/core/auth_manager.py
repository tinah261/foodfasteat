"""
Gestionnaire d'authentification
"""
from kivy.logger import Logger
from kivy.storage.jsonstore import JsonStore
from config.settings import settings
import os


class AuthManager:
    """Gère l'authentification et le stockage du token"""
    
    def __init__(self, api_client):
        self.api_client = api_client
        
        # Stockage local
        storage_path = os.path.join(os.path.expanduser('~'), '.fooddelivery_auth.json')
        self.store = JsonStore(storage_path)
        
        # Charger le token au démarrage
        self._load_token()
    
    def _load_token(self):
        """Charge le token depuis le stockage"""
        if self.store.exists(settings.TOKEN_KEY):
            token = self.store.get(settings.TOKEN_KEY)['value']
            self.api_client.set_token(token)
            Logger.info("AuthManager: Token loaded from storage")
    
    def _save_token(self, token):
        """Sauvegarde le token dans le stockage"""
        self.store.put(settings.TOKEN_KEY, value=token)
        self.api_client.set_token(token)
        Logger.info("AuthManager: Token saved to storage")
    
    def _save_user_data(self, user_data):
        """Sauvegarde les données utilisateur"""
        self.store.put(settings.USER_DATA_KEY, value=user_data)
        Logger.info("AuthManager: User data saved")
    
    def get_token(self):
        """Récupère le token"""
        if self.store.exists(settings.TOKEN_KEY):
            return self.store.get(settings.TOKEN_KEY)['value']
        return None
    
    def get_user_data(self):
        """Récupère les données utilisateur"""
        if self.store.exists(settings.USER_DATA_KEY):
            return self.store.get(settings.USER_DATA_KEY)['value']
        return None
    
    def login(self, username, password, success_callback=None, error_callback=None):
        """Connexion"""
        Logger.info(f"AuthManager: Logging in user: {username}")
        
        def on_success(response):
            # Sauvegarder le token
            token = response.get('access_token')
            user_data = response.get('user')
            
            self._save_token(token)
            self._save_user_data(user_data)
            
            Logger.info("AuthManager: Login successful")
            
            if success_callback:
                success_callback(response)
        
        def on_error(error):
            Logger.error(f"AuthManager: Login failed: {error}")
            if error_callback:
                error_callback(error)
        
        # Requête POST avec form data
        self.api_client.post_form(
            '/api/auth/login',
            data={'username': username, 'password': password},
            success_callback=on_success,
            error_callback=on_error
        )
    
    def register(self, user_data, success_callback=None, error_callback=None):
        """Inscription"""
        Logger.info(f"AuthManager: Registering user: {user_data.get('username')}")
        
        def on_success(response):
            Logger.info("AuthManager: Registration successful")
            if success_callback:
                success_callback(response)
        
        def on_error(error):
            Logger.error(f"AuthManager: Registration failed: {error}")
            if error_callback:
                error_callback(error)
        
        self.api_client.post(
            '/api/auth/register',
            data=user_data,
            success_callback=on_success,
            error_callback=on_error
        )
    
    def verify_token(self, success_callback=None, error_callback=None):
        """Vérifie la validité du token"""
        Logger.info("AuthManager: Verifying token")
        
        def on_success(response):
            # Mettre à jour les données utilisateur
            self._save_user_data(response)
            
            if success_callback:
                success_callback(response)
        
        def on_error(error):
            # Token invalide, nettoyer
            self.logout()
            
            if error_callback:
                error_callback(error)
        
        self.api_client.get(
            '/api/auth/me',
            success_callback=on_success,
            error_callback=on_error
        )
    
    def logout(self):
        """Déconnexion"""
        Logger.info("AuthManager: Logging out")
        
        # Supprimer le token et les données
        if self.store.exists(settings.TOKEN_KEY):
            self.store.delete(settings.TOKEN_KEY)
        
        if self.store.exists(settings.USER_DATA_KEY):
            self.store.delete(settings.USER_DATA_KEY)
        
        # Réinitialiser l'API client
        self.api_client.set_token(None)