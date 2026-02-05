"""
Widget carte de restaurant
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty, NumericProperty, BooleanProperty, ObjectProperty
from kivy.lang import Builder
from models.restaurant import Restaurant

Builder.load_string('''
<RestaurantCard>:
    orientation: 'vertical'
    size_hint_y: None
    height: dp(180)
    padding: dp(10)
    spacing: dp(5)
    
    canvas.before:
        Color:
            rgba: 1, 1, 1, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(10)]
        Color:
            rgba: 0.9, 0.9, 0.9, 1
        Line:
            rounded_rectangle: self.x, self.y, self.width, self.height, dp(10)
            width: 1
    
    BoxLayout:
        size_hint_y: 0.6
        spacing: dp(10)
        
        # Image du restaurant
        AsyncImage:
            source: root.image_url or 'assets/images/restaurant_placeholder.png'
            size_hint_x: 0.3
            allow_stretch: True
            keep_ratio: True
        
        # Informations
        BoxLayout:
            orientation: 'vertical'
            spacing: dp(3)
            
            # Nom
            Label:
                text: root.restaurant_name
                font_size: dp(16)
                bold: True
                color: 0, 0, 0, 1
                halign: 'left'
                valign: 'top'
                text_size: self.size
                size_hint_y: 0.3
            
            # Type de cuisine
            Label:
                text: root.cuisine_type or ''
                font_size: dp(12)
                color: 0.5, 0.5, 0.5, 1
                halign: 'left'
                valign: 'top'
                text_size: self.size
                size_hint_y: 0.2
            
            # Note et nombre d'avis
            BoxLayout:
                size_hint_y: 0.25
                spacing: dp(5)
                
                Label:
                    text: root.rating_stars
                    font_size: dp(14)
                    color: 1, 0.7, 0, 1
                    halign: 'left'
                    size_hint_x: 0.6
                
                Label:
                    text: f'({root.total_ratings})'
                    font_size: dp(12)
                    color: 0.5, 0.5, 0.5, 1
                    halign: 'left'
                    size_hint_x: 0.4
            
            # Statut ouvert/fermé
            Label:
                text: root.status_text
                font_size: dp(12)
                bold: True
                color: root.status_color
                halign: 'left'
                valign: 'bottom'
                text_size: self.size
                size_hint_y: 0.25
    
    # Infos de livraison
    BoxLayout:
        size_hint_y: 0.4
        spacing: dp(15)
        padding: [dp(5), 0]
        
        # Distance
        BoxLayout:
            size_hint_x: 0.33
            spacing: dp(3)
            
            Label:
                text: '📍'
                font_size: dp(14)
                size_hint_x: 0.3
            
            Label:
                text: root.distance_text
                font_size: dp(12)
                color: 0, 0, 0, 1
                halign: 'left'
        
        # Temps de livraison
        BoxLayout:
            size_hint_x: 0.33
            spacing: dp(3)
            
            Label:
                text: '⏱️'
                font_size: dp(14)
                size_hint_x: 0.3
            
            Label:
                text: f'{root.delivery_time} min'
                font_size: dp(12)
                color: 0, 0, 0, 1
                halign: 'left'
        
        # Frais de livraison
        BoxLayout:
            size_hint_x: 0.34
            spacing: dp(3)
            
            Label:
                text: '💰'
                font_size: dp(14)
                size_hint_x: 0.3
            
            Label:
                text: root.delivery_fee_text
                font_size: dp(12)
                color: 0, 0, 0, 1
                halign: 'left'
''')


class RestaurantCard(BoxLayout):
    """Widget pour afficher une carte de restaurant"""
    
    restaurant_name = StringProperty('')
    cuisine_type = StringProperty('')
    image_url = StringProperty('')
    rating_stars = StringProperty('☆☆☆☆☆')
    total_ratings = NumericProperty(0)
    is_open = BooleanProperty(True)
    distance_text = StringProperty('--')
    delivery_time = NumericProperty(30)
    delivery_fee_text = StringProperty('--')
    restaurant = ObjectProperty(None)
    
    def __init__(self, restaurant: Restaurant = None, **kwargs):
        super().__init__(**kwargs)
        
        if restaurant:
            self.set_restaurant(restaurant)
    
    def set_restaurant(self, restaurant: Restaurant):
        """Configure la carte avec un restaurant"""
        self.restaurant = restaurant
        self.restaurant_name = restaurant.name
        self.cuisine_type = restaurant.cuisine_type or ''
        self.image_url = restaurant.logo_url or restaurant.cover_url or ''
        self.rating_stars = restaurant.rating_stars
        self.total_ratings = restaurant.total_ratings
        self.is_open = restaurant.is_open
        self.delivery_time = restaurant.average_delivery_time
        self.delivery_fee_text = restaurant.formatted_delivery_fee
        
        # Distance (à calculer avec géolocalisation)
        if restaurant.distance_from:
            if restaurant.distance_from < 1:
                self.distance_text = f"{int(restaurant.distance_from * 1000)} m"
            else:
                self.distance_text = f"{restaurant.distance_from:.1f} km"
    
    @property
    def status_text(self):
        """Texte du statut"""
        return 'Ouvert' if self.is_open else 'Fermé'
    
    @property
    def status_color(self):
        """Couleur du statut"""
        return (0.2, 0.8, 0.2, 1) if self.is_open else (1, 0.2, 0.2, 1)