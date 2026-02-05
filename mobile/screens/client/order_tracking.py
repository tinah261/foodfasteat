"""
Écran de suivi de commande en temps réel
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import ObjectProperty, StringProperty, ListProperty
from kivy.lang import Builder
from kivy.app import App
from kivy.clock import Clock
from models.order import Order
from config.constants import ORDER_STATUS_LABELS

Builder.load_string('''
<OrderTrackingScreen>:
    name: 'order_tracking'
    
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
                on_press: root.go_home()
            
            Label:
                text: f'Commande #{root.order_number}'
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
                spacing: dp(20)
                padding: dp(15)
                size_hint_y: None
                height: self.minimum_height
                
                # Message de succès
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    padding: dp(20)
                    size_hint_y: None
                    height: dp(150)
                    
                    canvas.before:
                        Color:
                            rgba: 0.2, 0.8, 0.2, 0.1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                    
                    Label:
                        text: '✓'
                        font_size: dp(50)
                        color: 0.2, 0.8, 0.2, 1
                        size_hint_y: None
                        height: dp(60)
                    
                    Label:
                        text: 'Commande confirmée !'
                        font_size: dp(18)
                        bold: True
                        color: 0, 0, 0, 1
                        size_hint_y: None
                        height: dp(30)
                    
                    Label:
                        text: 'Nous préparons votre commande'
                        font_size: dp(14)
                        color: 0.5, 0.5, 0.5, 1
                        size_hint_y: None
                        height: dp(25)
                
                # Statut actuel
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
                
                # Timeline
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(15)
                    size_hint_y: None
                    height: dp(400)
                    
                    Label:
                        text: 'Progression'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
                    # Étapes (timeline verticale)
                    BoxLayout:
                        id: timeline_container
                        orientation: 'vertical'
                        spacing: dp(10)
                        size_hint_y: None
                        height: dp(350)
                
                # Détails de livraison
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    padding: dp(15)
                    size_hint_y: None
                    height: dp(200)
                    
                    canvas.before:
                        Color:
                            rgba: 0.95, 0.95, 0.95, 1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                    
                    Label:
                        text: 'Détails de livraison'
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
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    Label:
                        text: f'⏱️ Temps estimé: {root.estimated_time}'
                        font_size: dp(13)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    Label:
                        text: f'💰 Total: {root.total_price}'
                        font_size: dp(14)
                        bold: True
                        color: 0.2, 0.6, 1, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                
                # Boutons d'action
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(120)
                    
                    Button:
                        text: 'Voir mes commandes'
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 0.2, 0.6, 1, 1
                        on_press: root.go_to_orders()
                    
                    Button:
                        text: "Retour à l'accueil"
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 0.5, 0.5, 0.5, 1
                        on_press: root.go_home()
                
                Widget:
                    size_hint_y: None
                    height: dp(20)
''')


class OrderTrackingScreen(Screen):
    """Écran de suivi de commande"""
    
    order = ObjectProperty(None)
    order_number = StringProperty('')
    status_label = StringProperty('')
    status_color = ListProperty([0.5, 0.5, 0.5, 1])
    delivery_address = StringProperty('')
    delivery_distance = StringProperty('')
    estimated_time = StringProperty('')
    total_price = StringProperty('')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.update_event = None
    
    def set_order(self, order: Order):
        """Définit la commande à suivre"""
        self.order = order
        self.order_number = order.order_number
        self.update_display()
        
        # S'abonner aux mises à jour WebSocket
        app = App.get_running_app()
        if app.ws_client and app.ws_client.is_connected:
            app.ws_client.subscribe(f'order_{order.id}')
        
        # Polling toutes les 10 secondes
        self.start_polling()
    
    def update_display(self):
        """Met à jour l'affichage"""
        if not self.order:
            return
        
        self.status_label = self.order.status_label
        
        from config.constants import ORDER_STATUS_COLORS
        self.status_color = ORDER_STATUS_COLORS.get(self.order.status, [0.5, 0.5, 0.5, 1])
        
        self.delivery_address = self.order.delivery_address
        self.delivery_distance = self.order.formatted_distance
        self.estimated_time = self.order.formatted_delivery_time
        self.total_price = self.order.formatted_total
        
        # Mettre à jour la timeline
        self.update_timeline()
    
    def update_timeline(self):
        """Met à jour la timeline de progression"""
        container = self.ids.timeline_container
        container.clear_widgets()
        
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.graphics import Color, Ellipse, Line
        
        # Étapes
        steps = [
            ('pending', 'Commande reçue'),
            ('confirmed', 'Confirmée'),
            ('preparing', 'En préparation'),
            ('ready', 'Prête'),
            ('picked_up', 'Récupérée'),
            ('delivering', 'En livraison'),
            ('delivered', 'Livrée')
        ]
        
        current_index = next((i for i, (status, _) in enumerate(steps) if status == self.order.status), 0)
        
        for i, (status, label) in enumerate(steps):
            step_box = BoxLayout(
                size_hint_y=None,
                height=50,
                spacing=10
            )
            
            # Indicateur (cercle)
            indicator_box = BoxLayout(
                size_hint_x=None,
                width=40
            )
            
            is_completed = i <= current_index
            
            # Dessiner le cercle
            with indicator_box.canvas:
                if is_completed:
                    Color(0.2, 0.8, 0.2, 1)
                else:
                    Color(0.8, 0.8, 0.8, 1)
                
                Ellipse(pos=(10, 15), size=(20, 20))
                
                # Ligne verticale
                if i < len(steps) - 1:
                    if i < current_index:
                        Color(0.2, 0.8, 0.2, 1)
                    else:
                        Color(0.8, 0.8, 0.8, 1)
                    
                    Line(points=[20, 0, 20, 15], width=2)
            
            step_box.add_widget(indicator_box)
            
            # Label
            step_label = Label(
                text=label,
                font_size=14,
                bold=is_completed,
                color=(0, 0, 0, 1) if is_completed else (0.5, 0.5, 0.5, 1),
                halign='left',
                valign='middle',
                text_size=(None, None)
            )
            step_box.add_widget(step_label)
            
            container.add_widget(step_box)
    
    def start_polling(self):
        """Démarre le polling pour les mises à jour"""
        self.stop_polling()
        self.update_event = Clock.schedule_interval(self.refresh_order, 10)
    
    def stop_polling(self):
        """Arrête le polling"""
        if self.update_event:
            self.update_event.cancel()
            self.update_event = None
    
    def refresh_order(self, dt):
        """Rafraîchit les données de la commande"""
        if not self.order:
            return
        
        app = App.get_running_app()
        app.api_client.get(
            f'/api/orders/{self.order.id}',
            success_callback=self.on_order_refreshed,
            error_callback=lambda e: None  # Ignorer les erreurs silencieusement
        )
    
    def on_order_refreshed(self, response):
        """Callback après rafraîchissement"""
        self.order = Order.from_dict(response)
        self.update_display()
    
    def update_courier_location(self, message):
        """Met à jour la position du livreur (appelé depuis main.py)"""
        # Ici on pourrait afficher la position sur une carte
        pass
    
    def go_to_orders(self):
        """Va vers l'historique des commandes"""
        self.stop_polling()
        self.manager.current = 'order_history'
    
    def go_home(self):
        """Retourne à l'accueil"""
        self.stop_polling()
        self.manager.current = 'client_home'
    
    def on_leave(self):
        """Appelé quand on quitte l'écran"""
        self.stop_polling()
        
        # Se désabonner du WebSocket
        if self.order:
            app = App.get_running_app()
            if app.ws_client and app.ws_client.is_connected:
                app.ws_client.unsubscribe(f'order_{self.order.id}')