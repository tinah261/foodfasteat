"""
Écran des commandes disponibles
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import ListProperty
from kivy.lang import Builder
from kivy.app import App
from kivy.clock import Clock
from models.order import Order
from widgets.order_card import OrderCard
from widgets.loading_spinner import LoadingSpinner
from widgets.empty_state import EmptyState

Builder.load_string('''
<AvailableOrdersScreen>:
    name: 'available_orders'
    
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
                text: 'Commandes disponibles'
                font_size: dp(18)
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
        
        # Info
        BoxLayout:
            size_hint_y: None
            height: dp(50)
            padding: [dp(15), 0]
            
            canvas.before:
                Color:
                    rgba: 0.95, 0.95, 0.95, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
            
            Label:
                text: 'ℹ️ Les commandes sont triées par proximité'
                font_size: dp(13)
                color: 0.5, 0.5, 0.5, 1
                halign: 'left'
                text_size: self.size
        
        # Contenu
        BoxLayout:
            id: content_container
            orientation: 'vertical'
''')


class AvailableOrdersScreen(Screen):
    """Écran des commandes disponibles"""
    
    available_orders = ListProperty([])
    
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
        """Démarre le rafraîchissement"""
        self.stop_auto_refresh()
        self.refresh_event = Clock.schedule_interval(
            lambda dt: self.refresh_orders(),
            15  # Toutes les 15 secondes
        )
    
    def stop_auto_refresh(self):
        """Arrête le rafraîchissement"""
        if self.refresh_event:
            self.refresh_event.cancel()
            self.refresh_event = None
    
    def load_orders(self):
        """Charge les commandes disponibles"""
        self.show_loading()
        
        app = App.get_running_app()
        
        # Commandes prêtes pour livraison (status = ready)
        app.api_client.get(
            '/api/orders/',
            params={'status': 'ready', 'limit': 50},
            success_callback=self.on_orders_loaded,
            error_callback=self.on_load_error
        )
    
    def on_orders_loaded(self, response):
        """Callback après chargement"""
        items = response.get('items', [])
        self.available_orders = [Order.from_dict(o) for o in items]
        
        # Trier par distance (si position connue)
        # TODO: Implémenter le tri par distance
        
        self.show_orders()
    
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
        
        if not self.available_orders:
            empty = EmptyState(
                icon='📦',
                title='Aucune commande',
                message='Aucune commande disponible pour le moment'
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
        
        for order in self.available_orders:
            card = self.create_order_card(order)
            list_layout.add_widget(card)
        
        scroll.add_widget(list_layout)
        container.add_widget(scroll)
    
    def create_order_card(self, order):
        """Crée une carte de commande avec bouton accepter"""
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        
        card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=180,
            padding=15,
            spacing=10
        )
        
        card.canvas.before.clear()
        from kivy.graphics import Color, RoundedRectangle, Line
        with card.canvas.before:
            Color(1, 1, 1, 1)
            RoundedRectangle(pos=card.pos, size=card.size, radius=[10])
            Color(0.9, 0.9, 0.9, 1)
            Line(
                rounded_rectangle=(card.x, card.y, card.width, card.height, 10),
                width=1
            )
        
        # En-tête
        header = BoxLayout(size_hint_y=None, height=30)
        header.add_widget(Label(
            text=f'Commande #{order.order_number}',
            font_size=16,
            bold=True,
            color=(0, 0, 0, 1),
            halign='left'
        ))
        header.add_widget(Label(
            text=order.formatted_total,
            font_size=16,
            bold=True,
            color=(0.2, 0.6, 1, 1),
            halign='right',
            size_hint_x=0.3
        ))
        card.add_widget(header)
        
        # Infos
        card.add_widget(Label(
            text=f'📍 {order.delivery_address}',
            font_size=13,
            color=(0.3, 0.3, 0.3, 1),
            halign='left',
            size_hint_y=None,
            height=40,
            text_size=(None, None)
        ))
        
        info_box = BoxLayout(size_hint_y=None, height=25)
        info_box.add_widget(Label(
            text=f'📏 {order.formatted_distance}',
            font_size=13,
            color=(0.5, 0.5, 0.5, 1),
            halign='left'
        ))
        info_box.add_widget(Label(
            text=f'⏱️ {order.formatted_delivery_time}',
            font_size=13,
            color=(0.5, 0.5, 0.5, 1),
            halign='right'
        ))
        card.add_widget(info_box)
        
        # Bouton accepter
        btn_accept = Button(
            text='Accepter cette livraison',
            size_hint_y=None,
            height=50,
            background_normal='',
            background_color=(0.2, 0.8, 0.2, 1),
            font_size=16,
            bold=True
        )
        btn_accept.bind(on_press=lambda x: self.accept_order(order))
        card.add_widget(btn_accept)
        
        return card
    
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
    
    def accept_order(self, order):
        """Accepte une commande"""
        # Note: L'API devrait avoir un endpoint pour assigner un courier
        # Pour l'instant, on change juste le statut à picked_up
        
        app = App.get_running_app()
        
        app.api_client.patch(
            f'/api/orders/{order.id}/status',
            data={'status': 'picked_up'},
            success_callback=lambda r: self.on_order_accepted(order),
            error_callback=lambda e: self.on_accept_error(e)
        )
    
    def on_order_accepted(self, order):
        """Callback après acceptation"""
        # Aller vers la livraison active
        active_screen = self.manager.get_screen('active_delivery')
        active_screen.set_order(order)
        self.manager.current = 'active_delivery'
    
    def on_accept_error(self, error):
        """Callback en cas d'erreur"""
        from kivy.uix.popup import Popup
        from kivy.uix.label import Label
        
        popup = Popup(
            title='Erreur',
            content=Label(text=f'Impossible d\'accepter: {error}'),
            size_hint=(0.8, 0.3)
        )
        popup.open()
    
    def go_back(self):
        """Retourne au dashboard"""
        self.manager.current = 'courier_dashboard'