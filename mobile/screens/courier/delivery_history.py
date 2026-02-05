"""
Écran historique des livraisons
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
<DeliveryHistoryScreen>:
    name: 'delivery_history'
    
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
                text: 'Historique des livraisons'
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
                on_press: root.refresh_history()
        
        # Filtres
        BoxLayout:
            size_hint_y: None
            height: dp(50)
            padding: [dp(15), 0]
            spacing: dp(10)
            
            Button:
                id: btn_all
                text: 'Toutes'
                background_normal: ''
                background_color: 0.2, 0.6, 1, 1
                on_press: root.filter_deliveries('all')
            
            Button:
                id: btn_completed
                text: 'Complétées'
                background_normal: ''
                background_color: 0.9, 0.9, 0.9, 1
                color: 0, 0, 0, 1
                on_press: root.filter_deliveries('delivered')
            
            Button:
                id: btn_cancelled
                text: 'Annulées'
                background_normal: ''
                background_color: 0.9, 0.9, 0.9, 1
                color: 0, 0, 0, 1
                on_press: root.filter_deliveries('cancelled')
        
        # Contenu
        BoxLayout:
            id: content_container
            orientation: 'vertical'
''')


class DeliveryHistoryScreen(Screen):
    """Écran historique des livraisons"""
    
    deliveries = ListProperty([])
    filtered_deliveries = ListProperty([])
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_filter = 'all'
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        self.load_history()
    
    def load_history(self):
        """Charge l'historique"""
        self.show_loading()
        
        app = App.get_running_app()
        
        # Charger toutes les commandes du courier
        app.api_client.get(
            '/api/orders/',
            params={'limit': 100},
            success_callback=self.on_history_loaded,
            error_callback=self.on_load_error
        )
    
    def on_history_loaded(self, response):
        """Callback après chargement"""
        items = response.get('items', [])
        
        # Filtrer seulement les commandes livrées ou annulées
        self.deliveries = [
            Order.from_dict(o) for o in items
            if o.get('status') in ['delivered', 'cancelled']
        ]
        
        self.filter_deliveries(self.current_filter)
    
    def on_load_error(self, error):
        """Callback en cas d'erreur"""
        self.show_error(f"Erreur: {error}")
    
    def refresh_history(self):
        """Rafraîchit l'historique"""
        self.load_history()
    
    def show_loading(self):
        """Affiche le spinner"""
        container = self.ids.content_container
        container.clear_widgets()
        
        spinner = LoadingSpinner(message='Chargement de l\'historique...')
        container.add_widget(spinner)
    
    def show_deliveries(self):
        """Affiche les livraisons"""
        container = self.ids.content_container
        container.clear_widgets()
        
        if not self.filtered_deliveries:
            empty = EmptyState(
                icon='📜',
                title='Aucune livraison',
                message='Aucune livraison dans cette catégorie'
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
        
        for delivery in self.filtered_deliveries:
            card = self.create_delivery_card(delivery)
            list_layout.add_widget(card)
        
        scroll.add_widget(list_layout)
        container.add_widget(scroll)
    
    def create_delivery_card(self, order):
        """Crée une carte de livraison avec détails"""
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        
        card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=160,
            padding=15,
            spacing=8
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
        
        # En-tête avec statut
        header = BoxLayout(size_hint_y=None, height=30)
        header.add_widget(Label(
            text=f'#{order.order_number}',
            font_size=16,
            bold=True,
            color=(0, 0, 0, 1),
            halign='left'
        ))
        
        # Badge de statut
        status_box = BoxLayout(size_hint_x=0.3)
        from config.constants import ORDER_STATUS_COLORS
        color = ORDER_STATUS_COLORS.get(order.status, [0.5, 0.5, 0.5, 1])
        
        with status_box.canvas.before:
            Color(*color)
            RoundedRectangle(pos=status_box.pos, size=status_box.size, radius=[15])
        
        status_box.add_widget(Label(
            text=order.status_label,
            font_size=12,
            bold=True,
            color=(1, 1, 1, 1)
        ))
        
        header.add_widget(status_box)
        card.add_widget(header)
        
        # Adresse
        card.add_widget(Label(
            text=f'📍 {order.delivery_address}',
            font_size=13,
            color=(0.3, 0.3, 0.3, 1),
            halign='left',
            size_hint_y=None,
            height=35,
            text_size=(None, None)
        ))
        
        # Infos de livraison
        info_box = BoxLayout(size_hint_y=None, height=25)
        info_box.add_widget(Label(
            text=f'📏 {order.formatted_distance}',
            font_size=12,
            color=(0.5, 0.5, 0.5, 1),
            halign='left'
        ))
        info_box.add_widget(Label(
            text=order.formatted_total,
            font_size=13,
            bold=True,
            color=(0.2, 0.6, 1, 1),
            halign='right'
        ))
        card.add_widget(info_box)
        
        # Date
        from utils.formatters import Formatters
        date_text = Formatters.format_datetime(order.created_at, '%d/%m/%Y %H:%M')
        card.add_widget(Label(
            text=f'📅 {date_text}',
            font_size=12,
            color=(0.5, 0.5, 0.5, 1),
            halign='left',
            size_hint_y=None,
            height=25,
            text_size=(None, None)
        ))
        
        # Revenus estimés (70% du delivery_fee)
        earnings = order.delivery_fee * 0.7
        card.add_widget(Label(
            text=f'💰 Revenus: {earnings:.2f} €',
            font_size=13,
            bold=True,
            color=(0.2, 0.8, 0.2, 1),
            halign='left',
            size_hint_y=None,
            height=25,
            text_size=(None, None)
        ))
        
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
    
    def filter_deliveries(self, filter_type):
        """Filtre les livraisons"""
        self.current_filter = filter_type
        
        # Mettre à jour les boutons
        buttons = {
            'all': self.ids.btn_all,
            'delivered': self.ids.btn_completed,
            'cancelled': self.ids.btn_cancelled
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
            self.filtered_deliveries = self.deliveries.copy()
        else:
            self.filtered_deliveries = [
                d for d in self.deliveries
                if d.status == filter_type
            ]
        
        self.show_deliveries()
    
    def go_back(self):
        """Retourne au dashboard"""
        self.manager.current = 'courier_dashboard'