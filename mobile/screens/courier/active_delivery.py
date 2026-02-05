"""
Écran de livraison active
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import ObjectProperty, StringProperty, ListProperty
from kivy.lang import Builder
from kivy.app import App
from kivy.clock import Clock
from models.order import Order

Builder.load_string('''
<ActiveDeliveryScreen>:
    name: 'active_delivery'
    
    BoxLayout:
        orientation: 'vertical'
        
        # Header
        BoxLayout:
            size_hint_y: None
            height: dp(60)
            padding: dp(15)
            
            canvas.before:
                Color:
                    rgba: 0.2, 0.6, 1, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
            
            Button:
                text: '←'
                font_size: dp(24)
                size_hint_x: 0.15
                background_color: 0, 0, 0, 0
                color: 1, 1, 1, 1
                on_press: root.go_back()
            
            Label:
                text: f'Livraison #{root.order_number}'
                font_size: dp(18)
                bold: True
                color: 1, 1, 1, 1
                halign: 'center'
                size_hint_x: 0.7
            
            Widget:
                size_hint_x: 0.15
        
        ScrollView:
            do_scroll_x: False
            
            BoxLayout:
                orientation: 'vertical'
                spacing: dp(15)
                padding: dp(15)
                size_hint_y: None
                height: self.minimum_height
                
                # Statut
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(5)
                    size_hint_y: None
                    height: dp(80)
                    
                    Label:
                        text: 'Statut'
                        font_size: dp(14)
                        color: 0.5, 0.5, 0.5, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(50)
                        padding: dp(15)
                        
                        canvas.before:
                            Color:
                                rgba: root.status_color
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(25)]
                        
                        Label:
                            text: root.status_label
                            font_size: dp(16)
                            bold: True
                            color: 1, 1, 1, 1
                
                # Informations restaurant
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    padding: dp(15)
                    size_hint_y: None
                    height: dp(130)
                    
                    canvas.before:
                        Color:
                            rgba: 0.95, 0.95, 0.95, 1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                    
                    Label:
                        text: 'Restaurant (Récupération)'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
                    Label:
                        text: root.restaurant_address
                        font_size: dp(13)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(40)
                        text_size: self.size
                    
                    Button:
                        text: '📞 Appeler'
                        size_hint_y: None
                        height: dp(40)
                        background_normal: ''
                        background_color: 0.2, 0.6, 1, 1
                        on_press: root.call_restaurant()
                
                # Informations client
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    padding: dp(15)
                    size_hint_y: None
                    height: dp(150)
                    
                    canvas.before:
                        Color:
                            rgba: 0.95, 0.95, 0.95, 1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                    
                    Label:
                        text: 'Client (Livraison)'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
                    Label:
                        text: f'📍 {root.delivery_address}'
                        font_size: dp(13)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(40)
                        text_size: self.size
                    
                    Label:
                        text: f'📏 Distance: {root.delivery_distance}'
                        font_size: dp(13)
                        color: 0.5, 0.5, 0.5, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    Button:
                        text: f'📞 Appeler {root.customer_phone}'
                        size_hint_y: None
                        height: dp(40)
                        background_normal: ''
                        background_color: 0.2, 0.6, 1, 1
                        on_press: root.call_customer()
                
                # Détails de la commande
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    padding: dp(15)
                    size_hint_y: None
                    height: dp(150)
                    
                    canvas.before:
                        Color:
                            rgba: 0.95, 0.95, 0.95, 1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                    
                    Label:
                        text: 'Détails de la commande'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(25)
                        Label:
                            text: 'Total'
                            color: 0.3, 0.3, 0.3, 1
                            halign: 'left'
                        Label:
                            text: root.total_price
                            bold: True
                            color: 0, 0, 0, 1
                            halign: 'right'
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(25)
                        Label:
                            text: 'Paiement'
                            color: 0.3, 0.3, 0.3, 1
                            halign: 'left'
                        Label:
                            text: root.payment_method
                            color: 0, 0, 0, 1
                            halign: 'right'
                    
                    Label:
                        text: f'Articles: {root.total_items}'
                        font_size: dp(13)
                        color: 0.5, 0.5, 0.5, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                
                # Actions
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(170)
                    
                    Label:
                        text: 'Actions'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
                    Button:
                        text: 'Commencer la livraison'
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 0.2, 0.6, 1, 1
                        font_size: dp(15)
                        disabled: root.order.status != 'picked_up' if root.order else True
                        on_press: root.start_delivery()
                    
                    Button:
                        text: 'Marquer comme livrée'
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 0.2, 0.8, 0.2, 1
                        font_size: dp(15)
                        disabled: root.order.status != 'delivering' if root.order else True
                        on_press: root.complete_delivery()
                
                Widget:
                    size_hint_y: None
                    height: dp(20)
''')


class ActiveDeliveryScreen(Screen):
    """Écran de livraison active"""
    
    order = ObjectProperty(None)
    order_number = StringProperty('')
    status_label = StringProperty('')
    status_color = ListProperty([0.5, 0.5, 0.5, 1])
    restaurant_address = StringProperty('')
    delivery_address = StringProperty('')
    delivery_distance = StringProperty('')
    customer_phone = StringProperty('')
    total_price = StringProperty('')
    payment_method = StringProperty('')
    total_items = StringProperty('')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.refresh_event = None
    
    def set_order(self, order):
        """Définit la commande active"""
        self.order = order
        self.update_display()
        self.start_auto_refresh()
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        if not self.order:
            # Charger la livraison active
            self.load_active_delivery()
    
    def on_leave(self):
        """Appelé quand on quitte l'écran"""
        self.stop_auto_refresh()
    
    def start_auto_refresh(self):
        """Démarre le rafraîchissement"""
        self.stop_auto_refresh()
        self.refresh_event = Clock.schedule_interval(
            lambda dt: self.refresh_order(),
            10
        )
    
    def stop_auto_refresh(self):
        """Arrête le rafraîchissement"""
        if self.refresh_event:
            self.refresh_event.cancel()
            self.refresh_event = None
    
    def load_active_delivery(self):
        """Charge la livraison active"""
        app = App.get_running_app()
        
        app.api_client.get(
            '/api/orders/',
            success_callback=self.on_orders_loaded,
            error_callback=lambda e: None
        )
    
    def on_orders_loaded(self, response):
        """Callback après chargement"""
        orders = response.get('items', [])
        
        # Trouver la livraison active
        active = next(
            (Order.from_dict(o) for o in orders if o.get('status') in ['picked_up', 'delivering']),
            None
        )
        
        if active:
            self.set_order(active)
    
    def update_display(self):
        """Met à jour l'affichage"""
        if not self.order:
            return
        
        self.order_number = self.order.order_number
        self.status_label = self.order.status_label
        
        from config.constants import ORDER_STATUS_COLORS, PAYMENT_METHOD_LABELS
        self.status_color = ORDER_STATUS_COLORS.get(self.order.status, [0.5, 0.5, 0.5, 1])
        
        self.restaurant_address = "Restaurant - Adresse du restaurant"  # TODO: Charger l'adresse
        self.delivery_address = self.order.delivery_address
        self.delivery_distance = self.order.formatted_distance
        self.customer_phone = self.order.customer_phone
        self.total_price = self.order.formatted_total
        self.payment_method = PAYMENT_METHOD_LABELS.get(
            self.order.payment_method,
            self.order.payment_method
        )
        self.total_items = str(self.order.total_items)
    
    def refresh_order(self):
        """Rafraîchit la commande"""
        if not self.order:
            return
        
        app = App.get_running_app()
        
        app.api_client.get(
            f'/api/orders/{self.order.id}',
            success_callback=self.on_order_refreshed,
            error_callback=lambda e: None
        )
    
    def on_order_refreshed(self, response):
        """Callback après rafraîchissement"""
        self.order = Order.from_dict(response)
        self.update_display()
    
    def start_delivery(self):
        """Démarre la livraison"""
        self.update_status('delivering')
    
    def complete_delivery(self):
        """Marque comme livrée"""
        self.update_status('delivered')
    
    def update_status(self, new_status):
        """Met à jour le statut"""
        app = App.get_running_app()
        
        app.api_client.patch(
            f'/api/orders/{self.order.id}/status',
            data={'status': new_status},
            success_callback=self.on_status_updated,
            error_callback=lambda e: None
        )
    
    def on_status_updated(self, response):
        """Callback après mise à jour"""
        self.order = Order.from_dict(response)
        self.update_display()
        
        # Si livrée, retourner au dashboard
        if self.order.status == 'delivered':
            Clock.schedule_once(lambda dt: self.go_to_dashboard(), 1)
    
    def call_restaurant(self):
        """Appelle le restaurant"""
        # TODO: Implémenter l'appel
        from kivy.uix.popup import Popup
        from kivy.uix.label import Label
        
        popup = Popup(
            title='Appel',
            content=Label(text='Fonctionnalité d\'appel à implémenter'),
            size_hint=(0.7, 0.3)
        )
        popup.open()
    
    def call_customer(self):
        """Appelle le client"""
        # TODO: Implémenter l'appel
        from kivy.uix.popup import Popup
        from kivy.uix.label import Label
        
        popup = Popup(
            title='Appel',
            content=Label(text=f'Appel de {self.customer_phone}'),
            size_hint=(0.7, 0.3)
        )
        popup.open()
    
    def go_to_dashboard(self):
        """Retourne au dashboard"""
        self.manager.current = 'courier_dashboard'
    
    def go_back(self):
        """Retourne en arrière"""
        self.manager.current = 'courier_dashboard'