"""
Écran de statistiques restaurant
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty, StringProperty, ListProperty
from kivy.lang import Builder
from kivy.app import App

Builder.load_string('''
<RestaurantStatsScreen>:
    name: 'restaurant_stats'
    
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
                text: 'Statistiques'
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
                on_press: root.load_stats()
        
        ScrollView:
            do_scroll_x: False
            
            BoxLayout:
                orientation: 'vertical'
                spacing: dp(15)
                padding: dp(15)
                size_hint_y: None
                height: self.minimum_height
                
                # Période
                BoxLayout:
                    size_hint_y: None
                    height: dp(50)
                    spacing: dp(10)
                    
                    Button:
                        text: "Aujourd'hui"
                        background_normal: ''
                        background_color: 0.2, 0.6, 1, 1
                        on_press: root.change_period('today')
                    
                    Button:
                        text: 'Cette semaine'
                        background_normal: ''
                        background_color: 0.9, 0.9, 0.9, 1
                        color: 0, 0, 0, 1
                        on_press: root.change_period('week')
                    
                    Button:
                        text: 'Ce mois'
                        background_normal: ''
                        background_color: 0.9, 0.9, 0.9, 1
                        color: 0, 0, 0, 1
                        on_press: root.change_period('month')
                
                # Statistiques principales
                Label:
                    text: "Vue d'ensemble"
                    font_size: dp(18)
                    bold: True
                    color: 0, 0, 0, 1
                    halign: 'left'
                    size_hint_y: None
                    height: dp(35)
                    text_size: self.size
                
                # Grille de stats
                GridLayout:
                    cols: 2
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(280)
                    
                    # Total commandes
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(15)
                        
                        canvas.before:
                            Color:
                                rgba: 0.2, 0.6, 1, 0.1
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(10)]
                        
                        Label:
                            text: 'Commandes'
                            font_size: dp(13)
                            color: 0.5, 0.5, 0.5, 1
                            size_hint_y: 0.3
                        
                        Label:
                            text: str(root.total_orders)
                            font_size: dp(36)
                            bold: True
                            color: 0.2, 0.6, 1, 1
                            size_hint_y: 0.7
                    
                    # Revenus
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(15)
                        
                        canvas.before:
                            Color:
                                rgba: 0.2, 0.8, 0.2, 0.1
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(10)]
                        
                        Label:
                            text: 'Revenus'
                            font_size: dp(13)
                            color: 0.5, 0.5, 0.5, 1
                            size_hint_y: 0.3
                        
                        Label:
                            text: root.total_revenue
                            font_size: dp(28)
                            bold: True
                            color: 0.2, 0.8, 0.2, 1
                            size_hint_y: 0.7
                    
                    # Taux complétion
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(15)
                        
                        canvas.before:
                            Color:
                                rgba: 1, 0.7, 0, 0.1
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(10)]
                        
                        Label:
                            text: 'Complétées'
                            font_size: dp(13)
                            color: 0.5, 0.5, 0.5, 1
                            size_hint_y: 0.3
                        
                        Label:
                            text: f'{root.completion_rate}%'
                            font_size: dp(32)
                            bold: True
                            color: 1, 0.7, 0, 1
                            size_hint_y: 0.7
                    
                    # Panier moyen
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(15)
                        
                        canvas.before:
                            Color:
                                rgba: 0.8, 0.3, 1, 0.1
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(10)]
                        
                        Label:
                            text: 'Panier moyen'
                            font_size: dp(13)
                            color: 0.5, 0.5, 0.5, 1
                            size_hint_y: 0.3
                        
                        Label:
                            text: root.average_order
                            font_size: dp(26)
                            bold: True
                            color: 0.8, 0.3, 1, 1
                            size_hint_y: 0.7
                
                # Note moyenne
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    padding: dp(15)
                    size_hint_y: None
                    height: dp(120)
                    
                    canvas.before:
                        Color:
                            rgba: 0.95, 0.95, 0.95, 1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                    
                    Label:
                        text: 'Note moyenne'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(50)
                        
                        Label:
                            text: root.rating_stars
                            font_size: dp(32)
                            color: 1, 0.7, 0, 1
                            halign: 'left'
                            size_hint_x: 0.5
                        
                        Label:
                            text: f'{root.average_rating:.1f}/5.0'
                            font_size: dp(24)
                            bold: True
                            color: 0, 0, 0, 1
                            halign: 'right'
                            size_hint_x: 0.5
                    
                    Label:
                        text: f'{root.total_ratings} avis'
                        font_size: dp(13)
                        color: 0.5, 0.5, 0.5, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                
                # Plats populaires
                Label:
                    text: 'Plats les plus commandés'
                    font_size: dp(16)
                    bold: True
                    color: 0, 0, 0, 1
                    halign: 'left'
                    size_hint_y: None
                    height: dp(35)
                    text_size: self.size
                
                BoxLayout:
                    id: popular_items_container
                    orientation: 'vertical'
                    spacing: dp(5)
                    size_hint_y: None
                    height: dp(200)
                
                # Message info
                BoxLayout:
                    orientation: 'vertical'
                    padding: dp(20)
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(120)
                    
                    canvas.before:
                        Color:
                            rgba: 0.2, 0.6, 1, 0.1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                    
                    Label:
                        text: 'ℹ️'
                        font_size: dp(30)
                        size_hint_y: None
                        height: dp(40)
                    
                    Label:
                        text: 'Les statistiques sont calculées en temps réel'
                        font_size: dp(13)
                        color: 0.5, 0.5, 0.5, 1
                        halign: 'center'
                        text_size: self.size
                
                Widget:
                    size_hint_y: None
                    height: dp(20)
''')


class RestaurantStatsScreen(Screen):
    """Écran de statistiques restaurant"""
    
    total_orders = NumericProperty(0)
    total_revenue = StringProperty('0.00 €')
    completion_rate = NumericProperty(0)
    average_order = StringProperty('0.00 €')
    average_rating = NumericProperty(0)
    total_ratings = NumericProperty(0)
    rating_stars = StringProperty('☆☆☆☆☆')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_period = 'today'
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        self.load_stats()
    
    def load_stats(self):
        """Charge les statistiques"""
        app = App.get_running_app()
        
        # Charger les commandes
        app.api_client.get(
            '/api/orders/',
            params={'limit': 1000},  # Charger toutes les commandes
            success_callback=self.on_stats_loaded,
            error_callback=lambda e: None
        )
        
        # Charger les infos du restaurant (pour la note)
        app.api_client.get(
            '/api/restaurants/',
            success_callback=self.on_restaurant_loaded,
            error_callback=lambda e: None
        )
    
    def on_stats_loaded(self, response):
        """Callback après chargement des stats"""
        from models.order import Order
        
        orders = [Order.from_dict(o) for o in response.get('items', [])]
        
        # Calculer les stats
        self.total_orders = len(orders)
        
        # Revenus
        total = sum(o.total_price for o in orders if o.status == 'delivered')
        self.total_revenue = f'{total:.2f} €'
        
        # Taux de complétion
        if self.total_orders > 0:
            completed = sum(1 for o in orders if o.status == 'delivered')
            self.completion_rate = int((completed / self.total_orders) * 100)
        else:
            self.completion_rate = 0
        
        # Panier moyen
        if self.total_orders > 0:
            avg = total / self.total_orders
            self.average_order = f'{avg:.2f} €'
        else:
            self.average_order = '0.00 €'
        
        # Plats populaires
        self.calculate_popular_items(orders)
    
    def on_restaurant_loaded(self, response):
        """Callback après chargement du restaurant"""
        items = response.get('items', [])
        if items:
            restaurant = items[0]
            self.average_rating = restaurant.get('average_rating', 0)
            self.total_ratings = restaurant.get('total_ratings', 0)
            
            # Calculer les étoiles
            full_stars = int(self.average_rating)
            half_star = 1 if (self.average_rating - full_stars) >= 0.5 else 0
            empty_stars = 5 - full_stars - half_star
            
            self.rating_stars = '★' * full_stars + '☆' * half_star + '☆' * empty_stars
    
    def calculate_popular_items(self, orders):
        """Calcule les plats les plus commandés"""
        from collections import Counter
        
        # Compter les items
        item_counts = Counter()
        
        for order in orders:
            for item in order.items:
                item_counts[item.name] += item.quantity
        
        # Top 5
        top_items = item_counts.most_common(5)
        
        # Afficher
        container = self.ids.popular_items_container
        container.clear_widgets()
        
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        
        if not top_items:
            container.add_widget(Label(
                text='Aucune donnée disponible',
                color=(0.5, 0.5, 0.5, 1)
            ))
            return
        
        for i, (name, count) in enumerate(top_items, 1):
            item_box = BoxLayout(
                size_hint_y=None,
                height=35,
                spacing=10
            )
            
            # Rang
            item_box.add_widget(Label(
                text=f'#{i}',
                font_size=16,
                bold=True,
                color=(0.2, 0.6, 1, 1),
                size_hint_x=0.15
            ))
            
            # Nom
            item_box.add_widget(Label(
                text=name,
                font_size=14,
                color=(0, 0, 0, 1),
                halign='left',
                size_hint_x=0.65
            ))
            
            # Quantité
            item_box.add_widget(Label(
                text=f'{count}x',
                font_size=14,
                bold=True,
                color=(0.5, 0.5, 0.5, 1),
                halign='right',
                size_hint_x=0.2
            ))
            
            container.add_widget(item_box)
    
    def change_period(self, period):
        """Change la période de stats"""
        # Fonctionnalité à implémenter (filtrer par date)
        self.current_period = period
        from kivy.uix.popup import Popup
        from kivy.uix.label import Label
        
        popup = Popup(
            title='Information',
            content=Label(text='Filtrage par période à venir'),
            size_hint=(0.7, 0.3)
        )
        popup.open()
    
    def go_back(self):
        """Retourne au dashboard"""
        self.manager.current = 'restaurant_dashboard'