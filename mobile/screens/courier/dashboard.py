"""
Écran tableau de bord livreur
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty, NumericProperty, BooleanProperty
from kivy.lang import Builder
from kivy.app import App
from kivy.clock import Clock
from kivy.properties import ListProperty
from core.location_service import LocationService

Builder.load_string('''
<CourierDashboardScreen>:
    name: 'courier_dashboard'
    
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
                text: 'Courier Dashboard'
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
        
        # Toggle disponible/indisponible
        BoxLayout:
            size_hint_y: None
            height: dp(80)
            padding: dp(15)
            spacing: dp(10)
            
            canvas.before:
                Color:
                    rgba: root.status_bg_color
                Rectangle:
                    pos: self.pos
                    size: self.size
            
            BoxLayout:
                orientation: 'vertical'
                size_hint_x: 0.6
                
                Label:
                    text: 'Statut'
                    font_size: dp(14)
                    color: 1, 1, 1, 1
                    halign: 'left'
                    size_hint_y: 0.4
                
                Label:
                    text: root.status_text
                    font_size: dp(18)
                    bold: True
                    color: 1, 1, 1, 1
                    halign: 'left'
                    size_hint_y: 0.6
            
            Switch:
                id: status_switch
                active: root.is_available
                size_hint_x: 0.2
                on_active: root.toggle_availability(self.active)
            
            Label:
                text: 'ON' if root.is_available else 'OFF'
                font_size: dp(16)
                bold: True
                color: 1, 1, 1, 1
                size_hint_x: 0.2
        
        # Statistiques rapides
        BoxLayout:
            size_hint_y: None
            height: dp(120)
            padding: dp(15)
            spacing: dp(10)
            
            # Livraisons aujourd'hui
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
                    text: "Aujourd'hui"
                    font_size: dp(12)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: 0.3
                
                Label:
                    text: str(root.deliveries_today)
                    font_size: dp(32)
                    bold: True
                    color: 0.2, 0.6, 1, 1
                    size_hint_y: 0.5
                
                Label:
                    text: 'Livraisons'
                    font_size: dp(11)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: 0.2
            
            # Revenus aujourd'hui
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
                    text: 'Revenus'
                    font_size: dp(12)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: 0.3
                
                Label:
                    text: root.earnings_today
                    font_size: dp(28)
                    bold: True
                    color: 0.2, 0.8, 0.2, 1
                    size_hint_y: 0.5
                
                Label:
                    text: "Aujourd'hui"
                    font_size: dp(11)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: 0.2
            
            # Note moyenne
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
                    text: 'Note'
                    font_size: dp(12)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: 0.3
                
                Label:
                    text: f'{root.average_rating:.1f}'
                    font_size: dp(32)
                    bold: True
                    color: 1, 0.7, 0, 1
                    size_hint_y: 0.5
                
                Label:
                    text: root.rating_stars
                    font_size: dp(14)
                    color: 1, 0.7, 0, 1
                    size_hint_y: 0.2
        
        # Livraison active
        BoxLayout:
            orientation: 'vertical'
            spacing: dp(10)
            padding: dp(15)
            size_hint_y: None
            height: dp(150)
            
            Label:
                text: 'Livraison en cours'
                font_size: dp(16)
                bold: True
                color: 0, 0, 0, 1
                halign: 'left'
                size_hint_y: None
                height: dp(30)
                text_size: self.size
            
            BoxLayout:
                id: active_delivery_container
                orientation: 'vertical'
        
        # Menu rapide
        BoxLayout:
            orientation: 'vertical'
            spacing: dp(10)
            padding: dp(15)
            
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
                text: '📦 Commandes disponibles'
                size_hint_y: None
                height: dp(55)
                background_normal: ''
                background_color: 0.2, 0.6, 1, 1
                font_size: dp(16)
                on_press: root.go_to_available_orders()
            
            Button:
                text: '📊 Voir mes revenus'
                size_hint_y: None
                height: dp(55)
                background_normal: ''
                background_color: 0.5, 0.5, 0.5, 1
                font_size: dp(16)
                on_press: root.go_to_earnings()
            
            Button:
                text: '📜 Historique des livraisons'
                size_hint_y: None
                height: dp(55)
                background_normal: ''
                background_color: 0.5, 0.5, 0.5, 1
                font_size: dp(16)
                on_press: root.go_to_history()
''')


class CourierDashboardScreen(Screen):
    """Écran tableau de bord livreur"""
    
    courier_name = StringProperty('')
    is_available = BooleanProperty(False)
    status_text = StringProperty('Hors ligne')
    status_bg_color = ListProperty([0.5, 0.5, 0.5, 1])
    
    deliveries_today = NumericProperty(0)
    earnings_today = StringProperty('0.00 €')
    average_rating = NumericProperty(0)
    rating_stars = StringProperty('☆☆☆☆☆')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.courier_id = None
        self.location_service = LocationService()
        self.location_update_event = None
        self.refresh_event = None
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        app = App.get_running_app()
        
        if app.user_data:
            self.courier_name = app.user_data.get('full_name', 'Livreur')
        
        # Charger les données
        self.load_courier_info()
        self.load_dashboard_stats()
        
        # Demander les permissions de localisation
        self.location_service.request_permissions()
        
        # Démarrer le rafraîchissement
        self.start_auto_refresh()
    
    def on_leave(self):
        """Appelé quand on quitte l'écran"""
        self.stop_auto_refresh()
        self.stop_location_updates()
    
    def start_auto_refresh(self):
        """Démarre le rafraîchissement automatique"""
        self.stop_auto_refresh()
        self.refresh_event = Clock.schedule_interval(
            lambda dt: self.load_dashboard_stats(),
            20  # Toutes les 20 secondes
        )
    
    def stop_auto_refresh(self):
        """Arrête le rafraîchissement"""
        if self.refresh_event:
            self.refresh_event.cancel()
            self.refresh_event = None
    
    def load_courier_info(self):
        """Charge les infos du livreur"""
        app = App.get_running_app()
        
        app.api_client.get(
            '/api/couriers/me',
            success_callback=self.on_courier_loaded,
            error_callback=lambda e: None
        )
    
    def on_courier_loaded(self, response):
        """Callback après chargement du courier"""
        from models.courier import Courier
        
        courier = Courier.from_dict(response)
        self.courier_id = courier.id
        self.is_available = courier.is_available
        self.average_rating = courier.average_rating
        
        # Mettre à jour le statut
        self.update_status_display()
        
        # Calculer les étoiles
        full_stars = int(self.average_rating)
        half_star = 1 if (self.average_rating - full_stars) >= 0.5 else 0
        empty_stars = 5 - full_stars - half_star
        
        self.rating_stars = '★' * full_stars + '☆' * half_star + '☆' * empty_stars
    
    def load_dashboard_stats(self):
        """Charge les statistiques du dashboard"""
        app = App.get_running_app()
        
        # Charger les commandes assignées
        app.api_client.get(
            '/api/orders/',
            success_callback=self.on_stats_loaded,
            error_callback=lambda e: None
        )
    
    def on_stats_loaded(self, response):
        """Callback après chargement des stats"""
        from models.order import Order
        from datetime import datetime, timedelta
        
        orders = [Order.from_dict(o) for o in response.get('items', [])]
        
        # Filtrer les livraisons d'aujourd'hui
        today = datetime.now().date()
        today_orders = [
            o for o in orders
            if o.delivered_at and 
            datetime.fromisoformat(o.delivered_at.replace('Z', '+00:00')).date() == today
        ]
        
        self.deliveries_today = len(today_orders)
        
        # Calculer les revenus (estimation: 70% du delivery_fee)
        earnings = sum(o.delivery_fee * 0.7 for o in today_orders)
        self.earnings_today = f'{earnings:.2f} €'
        
        # Afficher la livraison active
        self.show_active_delivery(orders)
    
    def show_active_delivery(self, orders):
        """Affiche la livraison active s'il y en a une"""
        container = self.ids.active_delivery_container
        container.clear_widgets()
        
        from kivy.uix.label import Label
        from widgets.order_card import OrderCard
        
        # Trouver la livraison active
        active = next(
            (o for o in orders if o.status in ['picked_up', 'delivering']),
            None
        )
        
        if active:
            card = OrderCard(order=active)
            card.size_hint_y = None
            card.height = 100
            card.bind(on_touch_down=lambda instance, touch: self.go_to_active_delivery())
            container.add_widget(card)
        else:
            container.add_widget(Label(
                text='Aucune livraison en cours',
                color=(0.5, 0.5, 0.5, 1)
            ))
    
    def update_status_display(self):
        """Met à jour l'affichage du statut"""
        if self.is_available:
            self.status_text = 'En ligne - Disponible'
            self.status_bg_color = [0.2, 0.8, 0.2, 1]
        else:
            self.status_text = 'Hors ligne'
            self.status_bg_color = [0.5, 0.5, 0.5, 1]
    
    def toggle_availability(self, is_available):
        """Toggle la disponibilité"""
        if not self.courier_id:
            return
        
        app = App.get_running_app()
        
        app.api_client.patch(
            f'/api/couriers/{self.courier_id}/toggle-availability',
            success_callback=lambda r: self.on_availability_toggled(is_available),
            error_callback=lambda e: self.on_toggle_error()
        )
    
    def on_availability_toggled(self, is_available):
        """Callback après toggle"""
        self.is_available = is_available
        self.update_status_display()
        
        if is_available:
            # Démarrer les mises à jour de position
            self.start_location_updates()
        else:
            # Arrêter les mises à jour
            self.stop_location_updates()
        
        # Afficher un message
        from kivy.uix.label import Label
        from kivy.animation import Animation
        
        msg = Label(
            text=f'Vous êtes maintenant {"en ligne" if is_available else "hors ligne"}',
            size_hint=(None, None),
            size=(300, 50),
            pos=(self.width / 2 - 150, self.height - 150),
            color=(1, 1, 1, 1)
        )
        
        from kivy.graphics import Color, RoundedRectangle
        with msg.canvas.before:
            Color(0.2, 0.8, 0.2, 0.9) if is_available else Color(0.5, 0.5, 0.5, 0.9)
            RoundedRectangle(pos=msg.pos, size=msg.size, radius=[10])
        
        self.add_widget(msg)
        
        anim = Animation(opacity=0, duration=2)
        anim.bind(on_complete=lambda *args: self.remove_widget(msg))
        anim.start(msg)
    
    def on_toggle_error(self):
        """Callback en cas d'erreur"""
        # Remettre l'ancien état
        self.ids.status_switch.active = not self.ids.status_switch.active
    
    def start_location_updates(self):
        """Démarre les mises à jour de position"""
        def on_location(lat, lon):
            self.update_location(lat, lon)
        
        self.location_service.start(on_location=on_location)
        
        # Envoyer la position toutes les 10 secondes
        self.location_update_event = Clock.schedule_interval(
            lambda dt: self.send_location_update(),
            10
        )
    
    def stop_location_updates(self):
        """Arrête les mises à jour de position"""
        self.location_service.stop()
        
        if self.location_update_event:
            self.location_update_event.cancel()
            self.location_update_event = None
    
    def update_location(self, lat, lon):
        """Met à jour la position locale"""
        # La position est déjà mise à jour dans le location_service
        pass
    
    def send_location_update(self):
        """Envoie la position au serveur"""
        if not self.courier_id or not self.is_available:
            return
        
        location = self.location_service.get_current_location()
        
        app = App.get_running_app()
        app.api_client.patch(
            f'/api/couriers/{self.courier_id}/location',
            data={
                'latitude': location['latitude'],
                'longitude': location['longitude']
            },
            success_callback=lambda r: None,
            error_callback=lambda e: None
        )
    
    def go_to_available_orders(self):
        """Va vers les commandes disponibles"""
        self.manager.current = 'available_orders'
    
    def go_to_active_delivery(self):
        """Va vers la livraison active"""
        self.manager.current = 'active_delivery'
    
    def go_to_earnings(self):
        """Va vers les revenus"""
        self.manager.current = 'earnings'
    
    def go_to_history(self):
        """Va vers l'historique"""
        self.manager.current = 'delivery_history'
    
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