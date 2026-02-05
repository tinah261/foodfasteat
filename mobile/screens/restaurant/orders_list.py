"""
Écran liste des commandes restaurant
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import ListProperty, StringProperty
from kivy.lang import Builder
from kivy.app import App
from kivy.clock import Clock
from models.order import Order
from widgets.order_card import OrderCard
from widgets.loading_spinner import LoadingSpinner
from widgets.empty_state import EmptyState

Builder.load_string('''
<RestaurantOrdersListScreen>:
    name: 'restaurant_orders'
    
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
                text: 'Commandes'
                font_size: dp(20)
                bold: True
                color: 1, 1, 1, 1
                halign: 'center'
                size_hint_x: 0.7
            
            Button:
                text: '🔄'
                font_size: dp(24)
                size_hint_x: 0.15
                background_color: 0, 0, 0, 0
                color: 1, 1, 1, 1
                on_press: root.refresh_orders()
        
        # Filtres
        ScrollView:
            size_hint_y: None
            height: dp(50)
            do_scroll_y: False
            
            BoxLayout:
                size_hint_x: None
                width: self.minimum_width
                spacing: dp(10)
                padding: [dp(15), 0]
                
                Button:
                    id: btn_all
                    text: 'Toutes'
                    size_hint: None, None
                    size: dp(90), dp(35)
                    background_normal: ''
                    background_color: 0.2, 0.6, 1, 1
                    on_press: root.filter_orders('all')
                
                Button:
                    id: btn_pending
                    text: 'Nouvelles'
                    size_hint: None, None
                    size: dp(100), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_orders('pending')
                
                Button:
                    id: btn_confirmed
                    text: 'Confirmées'
                    size_hint: None, None
                    size: dp(110), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_orders('confirmed')
                
                Button:
                    id: btn_preparing
                    text: 'En préparation'
                    size_hint: None, None
                    size: dp(130), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_orders('preparing')
                
                Button:
                    id: btn_ready
                    text: 'Prêtes'
                    size_hint: None, None
                    size: dp(90), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_orders('ready')
        
        # Contenu
        BoxLayout:
            id: content_container
            orientation: 'vertical'
''')


class RestaurantOrdersListScreen(Screen):
    """Écran liste des commandes restaurant"""
    
    orders = ListProperty([])
    filtered_orders = ListProperty([])
    current_filter = StringProperty('all')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.refresh_event = None
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        self.load_orders()
        self.start_auto_refresh()
    
    def on_leave(self):
        """Appelé quand on quitte l'écran"""
        self.stop_auto_refresh()
    
    def start_auto_refresh(self):
        """Démarre le rafraîchissement automatique"""
        self.stop_auto_refresh()
        self.refresh_event = Clock.schedule_interval(
            lambda dt: self.refresh_orders(), 
            10  # Toutes les 10 secondes
        )
    
    def stop_auto_refresh(self):
        """Arrête le rafraîchissement"""
        if self.refresh_event:
            self.refresh_event.cancel()
            self.refresh_event = None
    
    def load_orders(self):
        """Charge les commandes"""
        self.show_loading()
        
        app = App.get_running_app()
        app.api_client.get(
            '/api/orders/',
            params={'limit': 100},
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
    
    def refresh_orders(self):
        """Rafraîchit les commandes"""
        self.load_orders()
    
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
                message='Aucune commande dans cette catégorie'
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
        
        # Mettre à jour les boutons
        buttons = {
            'all': self.ids.btn_all,
            'pending': self.ids.btn_pending,
            'confirmed': self.ids.btn_confirmed,
            'preparing': self.ids.btn_preparing,
            'ready': self.ids.btn_ready
        }
        
        for key, btn in buttons.items():
            if key == filter_type:
                btn.background_color = (0.2, 0.6, 1, 1)
                btn.color = (1, 1, 1, 1)
            else:
                btn.background_color = (0.9, 0.9, 0.9, 1)
                btn.color = (0, 0, 0, 1)
        
        # Filtrer
        if filter_type == 'all':
            self.filtered_orders = self.orders.copy()
        else:
            self.filtered_orders = [
                o for o in self.orders
                if o.status == filter_type
            ]
        
        self.show_orders()
    
    def on_order_click(self, instance, touch, order):
        """Gère le clic sur une commande"""
        if instance.collide_point(*touch.pos):
            detail_screen = self.manager.get_screen('restaurant_order_detail')
            detail_screen.set_order(order)
            self.manager.current = 'restaurant_order_detail'
    
    def go_back(self):
        """Retourne au dashboard"""
        self.manager.current = 'restaurant_dashboard'