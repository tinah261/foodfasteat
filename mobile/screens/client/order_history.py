"""
Écran d'historique des commandes
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import ListProperty
from kivy.lang import Builder
from kivy.app import App
from models.order import Order
from widgets.order_card import OrderCard
from widgets.loading_spinner import LoadingSpinner
from widgets.empty_state import EmptyState

Builder.load_string('''
<OrderHistoryScreen>:
    name: 'order_history'
    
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
                text: 'Mes commandes'
                font_size: dp(20)
                bold: True
                color: 1, 1, 1, 1
                halign: 'center'
                size_hint_x: 0.7
            
            Widget:
                size_hint_x: 0.15
        
        # Filtres
        BoxLayout:
            size_hint_y: None
            height: dp(50)
            padding: [dp(15), 0]
            spacing: dp(10)
            
            Button:
                text: 'Toutes'
                size_hint_x: 0.33
                background_normal: ''
                background_color: 0.2, 0.6, 1, 1
                on_press: root.filter_orders('all')
            
            Button:
                text: 'En cours'
                size_hint_x: 0.33
                background_normal: ''
                background_color: 0.9, 0.9, 0.9, 1
                color: 0, 0, 0, 1
                on_press: root.filter_orders('active')
            
            Button:
                text: 'Livrées'
                size_hint_x: 0.34
                background_normal: ''
                background_color: 0.9, 0.9, 0.9, 1
                color: 0, 0, 0, 1
                on_press: root.filter_orders('delivered')
        
        # Contenu
        BoxLayout:
            id: content_container
            orientation: 'vertical'
''')


class OrderHistoryScreen(Screen):
    """Écran d'historique des commandes"""
    
    orders = ListProperty([])
    filtered_orders = ListProperty([])
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_filter = 'all'
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        self.load_orders()
    
    def load_orders(self):
        """Charge les commandes"""
        self.show_loading()
        
        app = App.get_running_app()
        app.api_client.get(
            '/api/orders/',
            params={'limit': 50},
            success_callback=self.on_orders_loaded,
            error_callback=self.on_load_error
        )
    
    def on_orders_loaded(self, response):
        """Callback après chargement"""
        items = response.get('items', [])
        self.orders = [Order.from_dict(o) for o in items]
        self.filter_orders(self.current_filter)
    
    def on_load_error(self, error):
        """Callback en cas d'erreur"""
        self.show_error(f"Erreur: {error}")
    
    def show_loading(self):
        """Affiche le spinner"""
        container = self.ids.content_container
        container.clear_widgets()
        
        spinner = LoadingSpinner(message='Chargement des commandes...')
        container.add_widget(spinner)
    
    def show_orders(self):
        """Affiche les commandes"""
        container = self.ids.content_container
        container.clear_widgets()
        
        if not self.filtered_orders:
            empty = EmptyState(
                icon='📦',
                title='Aucune commande',
                message='Vous n\'avez pas encore passé de commande'
            )
            container.add_widget(empty)
            return
        
        from kivy.uix.scrollview import ScrollView
        from kivy.uix.boxlayout import BoxLayout
        
        scroll = ScrollView()
        list_layout = BoxLayout(
            orientation='vertical',
            spacing=10,
            padding=15,
            size_hint_y=None
        )
        list_layout.bind(minimum_height=list_layout.setter('height'))
        
        for order in self.filtered_orders:
            card = OrderCard(order=order)
            card.bind(on_touch_down=lambda instance, touch, o=order:
                     self.on_order_click(instance, touch, o))
            list_layout.add_widget(card)
        
        scroll.add_widget(list_layout)
        container.add_widget(scroll)
    
    def show_error(self, message):
        """Affiche une erreur"""
        container = self.ids.content_container
        container.clear_widgets()
        
        empty = EmptyState(
            icon='⚠️',
            title='Erreur',
            message=message
        )
        container.add_widget(empty)
    
    def filter_orders(self, filter_type):
        """Filtre les commandes"""
        self.current_filter = filter_type
        
        if filter_type == 'all':
            self.filtered_orders = self.orders.copy()
        elif filter_type == 'active':
            self.filtered_orders = [
                o for o in self.orders
                if o.status not in ['delivered', 'cancelled']
            ]
        elif filter_type == 'delivered':
            self.filtered_orders = [
                o for o in self.orders
                if o.status == 'delivered'
            ]
        
        self.show_orders()
    
    def on_order_click(self, instance, touch, order):
        """Gère le clic sur une commande"""
        if instance.collide_point(*touch.pos):
            # Aller vers le tracking
            tracking_screen = self.manager.get_screen('order_tracking')
            tracking_screen.set_order(order)
            self.manager.current = 'order_tracking'
    
    def go_back(self):
        """Retourne en arrière"""
        self.manager.current = 'client_home'