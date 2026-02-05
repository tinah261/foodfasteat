"""
Écran tableau de bord restaurant
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty, NumericProperty, BooleanProperty, ListProperty
from kivy.lang import Builder
from kivy.app import App
from kivy.clock import Clock
from models.order import Order

Builder.load_string('''
<RestaurantDashboardScreen>:
    name: 'restaurant_dashboard'
    
    BoxLayout:
        orientation: 'vertical'
        
        # Header
        BoxLayout:
            size_hint_y: None
            height: dp(60)
            padding: dp(15)
            spacing: dp(10)
            
            canvas.before:
                Color:
                    rgba: 0.2, 0.6, 1, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
            
            Label:
                text: 'Restaurant Dashboard'
                font_size: dp(20)
                bold: True
                color: 1, 1, 1, 1
                halign: 'left'
                size_hint_x: 0.7
            
            Button:
                text: '⚙️'
                font_size: dp(24)
                size_hint_x: 0.15
                background_color: 0, 0, 0, 0
                on_press: root.show_settings()
            
            Button:
                text: '🚪'
                font_size: dp(24)
                size_hint_x: 0.15
                background_color: 0, 0, 0, 0
                on_press: root.logout()
        
        # Toggle ouvert/fermé
        BoxLayout:
            size_hint_y: None
            height: dp(70)
            padding: dp(15)
            spacing: dp(10)
            
            canvas.before:
                Color:
                    rgba: 0.95, 0.95, 0.95, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
            
            Label:
                text: 'Statut du restaurant'
                font_size: dp(16)
                color: 0, 0, 0, 1
                halign: 'left'
                size_hint_x: 0.6
            
            Switch:
                id: status_switch
                active: root.is_open
                size_hint_x: 0.2
                on_active: root.toggle_status(self.active)
            
            Label:
                text: 'OUVERT' if root.is_open else 'FERMÉ'
                font_size: dp(14)
                bold: True
                color: (0.2, 0.8, 0.2, 1) if root.is_open else (1, 0.2, 0.2, 1)
                size_hint_x: 0.2
        
        # Statistiques rapides
        BoxLayout:
            size_hint_y: None
            height: dp(120)
            padding: dp(15)
            spacing: dp(10)
            
            # Nouvelles commandes
            BoxLayout:
                orientation: 'vertical'
                padding: dp(10)
                
                canvas.before:
                    Color:
                        rgba: 1, 0.7, 0, 0.1
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(10)]
                
                Label:
                    text: 'Nouvelles'
                    font_size: dp(12)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: 0.3
                
                Label:
                    text: str(root.pending_count)
                    font_size: dp(32)
                    bold: True
                    color: 1, 0.7, 0, 1
                    size_hint_y: 0.5
                
                Label:
                    text: 'Commandes'
                    font_size: dp(11)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: 0.2
            
            # En préparation
            BoxLayout:
                orientation: 'vertical'
                padding: dp(10)
                
                canvas.before:
                    Color:
                        rgba: 0.2, 0.6, 1, 0.1
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(10)]
                
                Label:
                    text: 'En cours'
                    font_size: dp(12)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: 0.3
                
                Label:
                    text: str(root.preparing_count)
                    font_size: dp(32)
                    bold: True
                    color: 0.2, 0.6, 1, 1
                    size_hint_y: 0.5
                
                Label:
                    text: 'Commandes'
                    font_size: dp(11)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: 0.2
            
            # Prêtes
            BoxLayout:
                orientation: 'vertical'
                padding: dp(10)
                
                canvas.before:
                    Color:
                        rgba: 0.2, 0.8, 0.2, 0.1
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(10)]
                
                Label:
                    text: 'Prêtes'
                    font_size: dp(12)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: 0.3
                
                Label:
                    text: str(root.ready_count)
                    font_size: dp(32)
                    bold: True
                    color: 0.2, 0.8, 0.2, 1
                    size_hint_y: 0.5
                
                Label:
                    text: 'Commandes'
                    font_size: dp(11)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: 0.2
        
        # Menu rapide
        BoxLayout:
            orientation: 'vertical'
            spacing: dp(10)
            padding: dp(15)
            size_hint_y: None
            height: dp(280)
            
            Label:
                text: 'Menu rapide'
                font_size: dp(16)
                bold: True
                color: 0, 0, 0, 1
                halign: 'left'
                size_hint_y: None
                height: dp(30)
                text_size: self.size
            
            Button:
                text: '📋 Voir les commandes'
                size_hint_y: None
                height: dp(55)
                background_normal: ''
                background_color: 0.2, 0.6, 1, 1
                font_size: dp(16)
                on_press: root.go_to_orders()
            
            Button:
                text: '🍕 Gérer le menu'
                size_hint_y: None
                height: dp(55)
                background_normal: ''
                background_color: 0.5, 0.5, 0.5, 1
                font_size: dp(16)
                on_press: root.go_to_menu()
            
            Button:
                text: '📊 Voir les statistiques'
                size_hint_y: None
                height: dp(55)
                background_normal: ''
                background_color: 0.5, 0.5, 0.5, 1
                font_size: dp(16)
                on_press: root.go_to_stats()
        
        # Dernières commandes
        BoxLayout:
            orientation: 'vertical'
            spacing: dp(5)
            padding: dp(15)
            
            BoxLayout:
                size_hint_y: None
                height: dp(40)
                
                Label:
                    text: 'Dernières commandes'
                    font_size: dp(16)
                    bold: True
                    color: 0, 0, 0, 1
                    halign: 'left'
                
                Button:
                    text: 'Tout voir →'
                    size_hint_x: 0.3
                    background_color: 0, 0, 0, 0
                    color: 0.2, 0.6, 1, 1
                    on_press: root.go_to_orders()
            
            BoxLayout:
                id: recent_orders_container
                orientation: 'vertical'
''')


class RestaurantDashboardScreen(Screen):
    """Écran tableau de bord restaurant"""
    
    restaurant_name = StringProperty('')
    is_open = BooleanProperty(True)
    pending_count = NumericProperty(0)
    preparing_count = NumericProperty(0)
    ready_count = NumericProperty(0)
    recent_orders = ListProperty([])
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.restaurant_id = None
        self.refresh_event = None
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        app = App.get_running_app()
        
        if app.user_data:
            self.restaurant_name = app.user_data.get('full_name', 'Restaurant')
        
        # Charger les données
        self.load_restaurant_info()
        self.load_dashboard_stats()
        
        # Démarrer le rafraîchissement automatique
        self.start_auto_refresh()
        
        # S'abonner aux notifications WebSocket
        if app.ws_client and app.ws_client.is_connected:
            app.ws_client.subscribe('new_order')
    
    def on_leave(self):
        """Appelé quand on quitte l'écran"""
        self.stop_auto_refresh()
    
    def start_auto_refresh(self):
        """Démarre le rafraîchissement automatique"""
        self.stop_auto_refresh()
        self.refresh_event = Clock.schedule_interval(
            lambda dt: self.load_dashboard_stats(), 
            15  # Rafraîchir toutes les 15 secondes
        )
    
    def stop_auto_refresh(self):
        """Arrête le rafraîchissement automatique"""
        if self.refresh_event:
            self.refresh_event.cancel()
            self.refresh_event = None
    
    def load_restaurant_info(self):
        """Charge les infos du restaurant"""
        app = App.get_running_app()
        
        # Récupérer le restaurant de l'utilisateur
        app.api_client.get(
            '/api/restaurants/',
            success_callback=self.on_restaurant_loaded,
            error_callback=lambda e: None
        )
    
    def on_restaurant_loaded(self, response):
        """Callback après chargement du restaurant"""
        items = response.get('items', [])
        if items:
            restaurant = items[0]
            self.restaurant_id = restaurant.get('id')
            self.is_open = restaurant.get('is_open', True)
    
    def load_dashboard_stats(self):
        """Charge les statistiques du dashboard"""
        app = App.get_running_app()
        
        # Charger les commandes
        app.api_client.get(
            '/api/orders/',
            success_callback=self.on_stats_loaded,
            error_callback=lambda e: None
        )
    
    def on_stats_loaded(self, response):
        """Callback après chargement des stats"""
        orders = response.get('items', [])
        
        # Compter par statut
        self.pending_count = sum(1 for o in orders if o.get('status') == 'pending')
        self.preparing_count = sum(1 for o in orders if o.get('status') in ['confirmed', 'preparing'])
        self.ready_count = sum(1 for o in orders if o.get('status') == 'ready')
        
        # Dernières commandes (3 plus récentes)
        self.recent_orders = [Order.from_dict(o) for o in orders[:3]]
        self.show_recent_orders()
    
    def show_recent_orders(self):
        """Affiche les dernières commandes"""
        container = self.ids.recent_orders_container
        container.clear_widgets()
        
        if not self.recent_orders:
            from kivy.uix.label import Label
            container.add_widget(Label(
                text='Aucune commande récente',
                color=(0.5, 0.5, 0.5, 1),
                size_hint_y=None,
                height=50
            ))
            return
        
        from widgets.order_card import OrderCard
        
        for order in self.recent_orders:
            card = OrderCard(order=order)
            card.size_hint_y = None
            card.height = 120
            card.bind(on_touch_down=lambda instance, touch, o=order:
                     self.on_order_click(instance, touch, o))
            container.add_widget(card)
    
    def on_order_click(self, instance, touch, order):
        """Gère le clic sur une commande"""
        if instance.collide_point(*touch.pos):
            detail_screen = self.manager.get_screen('restaurant_order_detail')
            detail_screen.set_order(order)
            self.manager.current = 'restaurant_order_detail'
    
    def toggle_status(self, is_open):
        """Change le statut ouvert/fermé"""
        if not self.restaurant_id:
            return
        
        app = App.get_running_app()
        
        app.api_client.patch(
            f'/api/restaurants/{self.restaurant_id}/toggle-status',
            success_callback=lambda r: self.on_status_toggled(r, is_open),
            error_callback=lambda e: self.on_toggle_error(e)
        )
    
    def on_status_toggled(self, response, is_open):
        """Callback après changement de statut"""
        self.is_open = is_open
        
        from kivy.uix.label import Label
        from kivy.animation import Animation
        
        msg = Label(
            text=f'Restaurant {"ouvert" if is_open else "fermé"}',
            size_hint=(None, None),
            size=(300, 50),
            pos=(self.width / 2 - 150, self.height - 150),
            color=(1, 1, 1, 1)
        )
        
        from kivy.graphics import Color, RoundedRectangle
        with msg.canvas.before:
            Color(0.2, 0.8, 0.2, 0.9) if is_open else Color(1, 0.5, 0, 0.9)
            RoundedRectangle(pos=msg.pos, size=msg.size, radius=[10])
        
        self.add_widget(msg)
        
        anim = Animation(opacity=0, duration=2)
        anim.bind(on_complete=lambda *args: self.remove_widget(msg))
        anim.start(msg)
    
    def on_toggle_error(self, error):
        """Callback en cas d'erreur de toggle"""
        # Remettre l'ancien état
        self.ids.status_switch.active = not self.ids.status_switch.active
    
    def go_to_orders(self):
        """Va vers la liste des commandes"""
        self.manager.current = 'restaurant_orders'
    
    def go_to_menu(self):
        """Va vers la gestion du menu"""
        self.manager.current = 'menu_management'
    
    def go_to_stats(self):
        """Va vers les statistiques"""
        self.manager.current = 'restaurant_stats'
    
    def show_settings(self):
        """Affiche les paramètres"""
        from kivy.uix.popup import Popup
        from kivy.uix.label import Label
        
        popup = Popup(
            title='Paramètres',
            content=Label(text='Fonctionnalité à venir'),
            size_hint=(0.8, 0.3)
        )
        popup.open()
    
    def logout(self):
        """Déconnexion"""
        app = App.get_running_app()
        app.logout()