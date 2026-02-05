"""
Food Delivery Mobile App
Point d'entrée principal avec gestion multi-interfaces
"""
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.properties import ObjectProperty, StringProperty, BooleanProperty
from kivy.clock import Clock
from kivy.logger import Logger
import json
import os

# Import des écrans communs
from screens.common.splash import SplashScreen
from screens.common.login import LoginScreen
from screens.common.register import RegisterScreen

# Import des écrans client
from screens.client.home import ClientHomeScreen
from screens.client.restaurant_list import RestaurantListScreen
from screens.client.restaurant_detail import RestaurantDetailScreen
from screens.client.cart import CartScreen
from screens.client.checkout import CheckoutScreen
from screens.client.order_tracking import OrderTrackingScreen
from screens.client.order_history import OrderHistoryScreen
from screens.client.profile import ClientProfileScreen

# Import des écrans restaurant
from screens.restaurant.dashboard import RestaurantDashboardScreen
from screens.restaurant.menu_management import MenuManagementScreen
from screens.restaurant.orders_list import RestaurantOrdersListScreen
from screens.client.restaurant_list import RestaurantListScreen
from screens.restaurant.order_detail import RestaurantOrderDetailScreen
from screens.restaurant.stats import RestaurantStatsScreen

# Import des écrans courier
from screens.courier.dashboard import CourierDashboardScreen
from screens.courier.available_orders import AvailableOrdersScreen
from screens.courier.active_delivery import ActiveDeliveryScreen
from screens.courier.delivery_history import DeliveryHistoryScreen
from screens.courier.earnings import EarningsScreen

# Import des services
from core.api_client import APIClient
from core.auth_manager import AuthManager
from core.websocket_client import WebSocketClient
from core.notification_service import NotificationService


class FoodDeliveryApp(App):
    """Application principale"""
    
    # Properties
    api_client = ObjectProperty(None)
    auth_manager = ObjectProperty(None)
    ws_client = ObjectProperty(None)
    notification_service = ObjectProperty(None)
    
    user_role = StringProperty('')
    user_data = ObjectProperty(None)
    is_authenticated = BooleanProperty(False)
    
    def build(self):
        """Construit l'application"""
        Logger.info("FoodDeliveryApp: Building application...")
        
        # Configuration de la fenêtre
        from kivy.core.window import Window
        Window.clearcolor = (1, 1, 1, 1)  # Fond blanc
        
        # Initialiser les services
        self._init_services()
        
        # Créer le gestionnaire d'écrans
        self.screen_manager = ScreenManager(transition=FadeTransition())
        
        # Ajouter tous les écrans
        self._add_screens()
        
        # Vérifier si déjà connecté
        Clock.schedule_once(self._check_auth_status, 0)
        
        return self.screen_manager
    
    def _init_services(self):
        """Initialise les services"""
        Logger.info("FoodDeliveryApp: Initializing services...")
        
        # API Client
        self.api_client = APIClient()
        
        # Auth Manager
        self.auth_manager = AuthManager(self.api_client)
        
        # WebSocket Client
        self.ws_client = WebSocketClient()
        
        # Notification Service
        self.notification_service = NotificationService()
        
        Logger.info("FoodDeliveryApp: Services initialized")
    
    def _add_screens(self):
        """Ajoute tous les écrans au ScreenManager"""
        Logger.info("FoodDeliveryApp: Adding screens...")
        
        # Écrans communs
        self.screen_manager.add_widget(SplashScreen(name='splash'))
        self.screen_manager.add_widget(LoginScreen(name='login'))
        self.screen_manager.add_widget(RegisterScreen(name='register'))
        
        # Écrans client
        self.screen_manager.add_widget(ClientHomeScreen(name='client_home'))
        self.screen_manager.add_widget(RestaurantListScreen(name='restaurant_list'))
        self.screen_manager.add_widget(RestaurantDetailScreen(name='restaurant_detail'))
        self.screen_manager.add_widget(CartScreen(name='cart'))
        self.screen_manager.add_widget(CheckoutScreen(name='checkout'))
        self.screen_manager.add_widget(OrderTrackingScreen(name='order_tracking'))
        self.screen_manager.add_widget(OrderHistoryScreen(name='order_history'))
        self.screen_manager.add_widget(ClientProfileScreen(name='client_profile'))
        
        # Écrans restaurant
        self.screen_manager.add_widget(RestaurantDashboardScreen(name='restaurant_dashboard'))
        self.screen_manager.add_widget(MenuManagementScreen(name='menu_management'))
        self.screen_manager.add_widget(RestaurantOrdersListScreen(name='restaurant_orders'))
        self.screen_manager.add_widget(RestaurantListScreen(name='restaurant_list'))
        self.screen_manager.add_widget(RestaurantOrderDetailScreen(name='restaurant_order_detail'))
        self.screen_manager.add_widget(RestaurantStatsScreen(name='restaurant_stats'))
        
        # Écrans courier
        self.screen_manager.add_widget(CourierDashboardScreen(name='courier_dashboard'))
        self.screen_manager.add_widget(AvailableOrdersScreen(name='available_orders'))
        self.screen_manager.add_widget(ActiveDeliveryScreen(name='active_delivery'))
        self.screen_manager.add_widget(DeliveryHistoryScreen(name='delivery_history'))
        self.screen_manager.add_widget(EarningsScreen(name='earnings'))
        
        Logger.info("FoodDeliveryApp: All screens added")
    
    def _check_auth_status(self, dt):
        """Vérifie si l'utilisateur est déjà connecté"""
        Logger.info("FoodDeliveryApp: Checking authentication status...")
        
        token = self.auth_manager.get_token()
        
        if token:
            # Vérifier la validité du token
            self.auth_manager.verify_token(
                success_callback=self._on_token_valid,
                error_callback=self._on_token_invalid
            )
        else:
            # Pas de token, aller au login
            self.screen_manager.current = 'login'
    
    def _on_token_valid(self, user_data):
        """Callback quand le token est valide"""
        Logger.info("FoodDeliveryApp: Token is valid")
        
        self.is_authenticated = True
        self.user_data = user_data
        self.user_role = user_data.get('role', '')
        
        # Connecter le WebSocket
        self._connect_websocket()
        
        # Rediriger vers l'écran approprié
        self._redirect_to_home()
    
    def _on_token_invalid(self, error):
        """Callback quand le token est invalide"""
        Logger.warning(f"FoodDeliveryApp: Token invalid: {error}")
        
        self.auth_manager.logout()
        self.screen_manager.current = 'login'
    
    def _connect_websocket(self):
        """Connecte le WebSocket"""
        token = self.auth_manager.get_token()
        if token:
            self.ws_client.connect(token)
            
            # S'abonner aux événements
            self.ws_client.on_message = self._on_websocket_message
    
    def _on_websocket_message(self, message):
        """Gère les messages WebSocket"""
        Logger.info(f"FoodDeliveryApp: WebSocket message: {message}")
        
        msg_type = message.get('type')
        
        if msg_type == 'order_update':
            self._handle_order_update(message)
        elif msg_type == 'new_order':
            self._handle_new_order(message)
        elif msg_type == 'courier_location_update':
            self._handle_courier_location(message)
    
    def _handle_order_update(self, message):
        """Gère les mises à jour de commande"""
        order_id = message.get('order_id')
        status = message.get('data', {}).get('status')
        
        # Afficher une notification
        self.notification_service.show_notification(
            title="Commande mise à jour",
            message=f"Votre commande #{order_id} est maintenant: {status}"
        )
    
    def _handle_new_order(self, message):
        """Gère les nouvelles commandes (pour restaurant)"""
        if self.user_role == 'restaurant':
            self.notification_service.show_notification(
                title="Nouvelle commande !",
                message="Vous avez reçu une nouvelle commande"
            )
    
    def _handle_courier_location(self, message):
        """Gère les mises à jour de position du livreur"""
        # Mettre à jour l'écran de tracking si actif
        current_screen = self.screen_manager.current_screen
        if hasattr(current_screen, 'update_courier_location'):
            current_screen.update_courier_location(message)
    
    def _redirect_to_home(self):
        """Redirige vers l'écran d'accueil selon le rôle"""
        role = self.user_role
        
        if role == 'client':
            self.screen_manager.current = 'client_home'
        elif role == 'restaurant':
            self.screen_manager.current = 'restaurant_dashboard'
        elif role == 'courier':
            self.screen_manager.current = 'courier_dashboard'
        else:
            self.screen_manager.current = 'login'
    
    def login(self, username, password, callback=None):
        """Connexion de l'utilisateur"""
        def on_success(response):
            self.is_authenticated = True
            self.user_data = response.get('user', {})
            self.user_role = self.user_data.get('role', '')
            
            # Connecter WebSocket
            self._connect_websocket()
            
            # Rediriger
            self._redirect_to_home()
            
            if callback:
                callback(True, response)
        
        def on_error(error):
            if callback:
                callback(False, error)
        
        self.auth_manager.login(username, password, on_success, on_error)
    
    def register(self, user_data, callback=None):
        """Inscription d'un nouvel utilisateur"""
        def on_success(response):
            if callback:
                callback(True, response)
        
        def on_error(error):
            if callback:
                callback(False, error)
        
        self.auth_manager.register(user_data, on_success, on_error)
    
    def logout(self):
        """Déconnexion de l'utilisateur"""
        # Déconnecter WebSocket
        self.ws_client.disconnect()
        
        # Déconnecter
        self.auth_manager.logout()
        
        # Réinitialiser
        self.is_authenticated = False
        self.user_data = None
        self.user_role = ''
        
        # Retourner au login
        self.screen_manager.current = 'login'
    
    def on_pause(self):
        """Appelé quand l'app passe en arrière-plan"""
        return True
    
    def on_resume(self):
        """Appelé quand l'app revient au premier plan"""
        # Reconnecter le WebSocket si nécessaire
        if self.is_authenticated and not self.ws_client.is_connected:
            self._connect_websocket()
    
    def on_stop(self):
        """Appelé quand l'app se ferme"""
        # Déconnecter proprement
        if self.ws_client:
            self.ws_client.disconnect()


if __name__ == '__main__':
    FoodDeliveryApp().run()