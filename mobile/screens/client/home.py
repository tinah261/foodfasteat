"""
Écran d'accueil client
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty, ObjectProperty, ListProperty
from kivy.lang import Builder
from kivy.app import App
from kivy.clock import Clock
from models.restaurant import Restaurant
from widgets.restaurant_card import RestaurantCard
from widgets.loading_spinner import LoadingSpinner
from widgets.empty_state import EmptyState

Builder.load_string('''
<ClientHomeScreen>:
    name: 'client_home'
    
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
                text: 'Food Delivery'
                font_size: dp(20)
                bold: True
                color: 1, 1, 1, 1
                halign: 'left'
                size_hint_x: 0.7
            
            Button:
                text: '🛒'
                font_size: dp(24)
                size_hint_x: 0.15
                background_color: 0, 0, 0, 0
                on_press: root.go_to_cart()
            
            Button:
                text: '👤'
                font_size: dp(24)
                size_hint_x: 0.15
                background_color: 0, 0, 0, 0
                on_press: root.go_to_profile()
        
        Button:
            text: 'Voir tous les restaurants →'
            size_hint_y: None
            height: dp(50)
            background_normal: ''
            background_color: 0.2, 0.6, 1, 1
            on_press: root.go_to_restaurant_list()
        # Barre de recherche
        BoxLayout:
            size_hint_y: None
            height: dp(60)
            padding: dp(15)
            
            TextInput:
                id: search_input
                hint_text: 'Rechercher un restaurant...'
                size_hint_y: None
                height: dp(45)
                padding: [dp(15), dp(10)]
                font_size: dp(14)
                on_text: root.on_search(self.text)
                
                canvas.before:
                    Color:
                        rgba: 1, 1, 1, 1
                    RoundedRectangle:
                        pos: self.pos
                        size: self.size
                        radius: [dp(22)]
                    Color:
                        rgba: 0.8, 0.8, 0.8, 1
                    Line:
                        rounded_rectangle: self.x, self.y, self.width, self.height, dp(22)
                        width: 1
        
        # Filtres rapides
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
                    text: 'Tous'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.2, 0.6, 1, 1
                    on_press: root.filter_by_category('all')
                
                Button:
                    text: 'Italien'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_by_category('Italien')
                
                Button:
                    text: 'Chinois'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_by_category('Chinois')
                
                Button:
                    text: 'Fast Food'
                    size_hint: None, None
                    size: dp(100), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_by_category('Fast Food')
                
                Button:
                    text: 'Pizza'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_by_category('Pizza')
        
        # Contenu principal
        BoxLayout:
            id: content_container
            orientation: 'vertical'
            
            # Liste des restaurants (ajoutée dynamiquement)
''')


class ClientHomeScreen(Screen):
    """Écran d'accueil client"""
    
    user_name = StringProperty('')
    restaurants = ListProperty([])
    filtered_restaurants = ListProperty([])
    is_loading = ObjectProperty(False)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_filter = 'all'
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        app = App.get_running_app()
        if app.user_data:
            self.user_name = app.user_data.get('full_name', 'Client')
        
        # Charger les restaurants
        self.load_restaurants()
    
    def load_restaurants(self):
        """Charge la liste des restaurants"""
        self.show_loading()
        
        app = App.get_running_app()
        app.api_client.get(
            '/api/restaurants/',
            params={'is_open': True, 'limit': 50},
            success_callback=self.on_restaurants_loaded,
            error_callback=self.on_load_error
        )
    
    def on_restaurants_loaded(self, response):
        """Callback après chargement des restaurants"""
        items = response.get('items', [])
        self.restaurants = [Restaurant.from_dict(r) for r in items]
        self.filtered_restaurants = self.restaurants.copy()
        self.show_restaurants()
    
    def on_load_error(self, error):
        """Callback en cas d'erreur"""
        self.show_error(f"Erreur: {error}")
    
    def show_loading(self):
        """Affiche le spinner de chargement"""
        container = self.ids.content_container
        container.clear_widgets()
        
        spinner = LoadingSpinner(message='Chargement des restaurants...')
        container.add_widget(spinner)
    
    def go_to_restaurant_list(self, cuisine_type=None):
        """Va vers la liste détaillée des restaurants"""
        list_screen = self.manager.get_screen('restaurant_list')
        list_screen.set_filter(cuisine_type)
        self.manager.current = 'restaurant_list'
    
    def show_restaurants(self):
        """Affiche la liste des restaurants"""
        container = self.ids.content_container
        container.clear_widgets()
        
        if not self.filtered_restaurants:
            empty = EmptyState(
                icon='🍽️',
                title='Aucun restaurant',
                message='Aucun restaurant disponible pour le moment'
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
        
        for restaurant in self.filtered_restaurants:
            card = RestaurantCard(restaurant=restaurant)
            card.bind(on_touch_down=lambda instance, touch, r=restaurant: 
                     self.on_restaurant_click(instance, touch, r))
            list_layout.add_widget(card)
        
        scroll.add_widget(list_layout)
        container.add_widget(scroll)
    
    def show_error(self, message):
        """Affiche un message d'erreur"""
        container = self.ids.content_container
        container.clear_widgets()
        
        empty = EmptyState(
            icon='⚠️',
            title='Erreur',
            message=message
        )
        container.add_widget(empty)
    
    def on_restaurant_click(self, instance, touch, restaurant):
        """Gère le clic sur une carte de restaurant"""
        if instance.collide_point(*touch.pos):
            # Aller vers les détails du restaurant
            app = App.get_running_app()
            detail_screen = app.screen_manager.get_screen('restaurant_detail')
            detail_screen.set_restaurant(restaurant)
            app.screen_manager.current = 'restaurant_detail'
    
    def on_search(self, text):
        """Gère la recherche"""
        text = text.lower().strip()
        
        if not text:
            self.filtered_restaurants = self.restaurants.copy()
        else:
            self.filtered_restaurants = [
                r for r in self.restaurants
                if text in r.name.lower() or 
                   (r.cuisine_type and text in r.cuisine_type.lower()) or
                   text in r.city.lower()
            ]
        
        self.show_restaurants()
    
    def filter_by_category(self, category):
        """Filtre par catégorie"""
        self.current_filter = category
        
        if category == 'all':
            self.filtered_restaurants = self.restaurants.copy()
        else:
            self.filtered_restaurants = [
                r for r in self.restaurants
                if r.cuisine_type and category.lower() in r.cuisine_type.lower()
            ]
        
        self.show_restaurants()
    
    def go_to_cart(self):
        """Va vers le panier"""
        self.manager.current = 'cart'
    
    def go_to_profile(self):
        """Va vers le profil"""
        self.manager.current = 'client_profile'