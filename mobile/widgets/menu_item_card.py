"""
Widget carte d'item de menu
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty, NumericProperty, BooleanProperty, ObjectProperty
from kivy.lang import Builder
from models.menu import MenuItem

Builder.load_string('''
<MenuItemCard>:
    orientation: 'horizontal'
    size_hint_y: None
    height: dp(120)
    padding: dp(10)
    spacing: dp(10)
    
    canvas.before:
        Color:
            rgba: 1, 1, 1, 1
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(8)]
        Color:
            rgba: 0.9, 0.9, 0.9, 1
        Line:
            rounded_rectangle: self.x, self.y, self.width, self.height, dp(8)
            width: 1
    
    # Image
    AsyncImage:
        source: root.image_url or 'assets/images/food_placeholder.png'
        size_hint_x: 0.3
        allow_stretch: True
        keep_ratio: True
    
    # Informations
    BoxLayout:
        orientation: 'vertical'
        spacing: dp(5)
        
        # Nom
        Label:
            text: root.item_name
            font_size: dp(16)
            bold: True
            color: 0, 0, 0, 1
            halign: 'left'
            valign: 'top'
            text_size: self.size
            size_hint_y: 0.25
        
        # Description
        Label:
            text: root.description
            font_size: dp(12)
            color: 0.3, 0.3, 0.3, 1
            halign: 'left'
            valign: 'top'
            text_size: self.size
            shorten: True
            shorten_from: 'right'
            size_hint_y: 0.35
        
        # Icônes diététiques
        Label:
            text: root.dietary_icons
            font_size: dp(14)
            halign: 'left'
            size_hint_y: 0.2
        
        # Prix et bouton
        BoxLayout:
            size_hint_y: 0.2
            spacing: dp(5)
            
            Label:
                text: root.price_text
                font_size: dp(16)
                bold: True
                color: 0.2, 0.6, 1, 1
                halign: 'left'
                size_hint_x: 0.5
            
            Button:
                text: '+' if root.is_available else 'Indisponible'
                size_hint_x: 0.5
                disabled: not root.is_available
                background_color: 0.2, 0.6, 1, 1 if root.is_available else 0.5, 0.5, 0.5, 1
                on_press: root.on_add_to_cart()
''')


class MenuItemCard(BoxLayout):
    """Widget pour afficher une carte d'item de menu"""
    
    item_name = StringProperty('')
    description = StringProperty('')
    price_text = StringProperty('')
    image_url = StringProperty('')
    dietary_icons = StringProperty('')
    is_available = BooleanProperty(True)
    menu_item = ObjectProperty(None)
    on_add = ObjectProperty(None)
    
    def __init__(self, menu_item: MenuItem = None, on_add=None, **kwargs):
        super().__init__(**kwargs)
        
        self.on_add = on_add
        
        if menu_item:
            self.set_menu_item(menu_item)
    
    def set_menu_item(self, menu_item: MenuItem):
        """Configure la carte avec un item"""
        self.menu_item = menu_item
        self.item_name = menu_item.name
        self.description = menu_item.description or ''
        self.price_text = menu_item.formatted_price
        self.image_url = menu_item.image_url or ''
        self.dietary_icons = menu_item.dietary_icons
        self.is_available = menu_item.is_available
    
    def on_add_to_cart(self):
        """Callback ajout au panier"""
        if self.on_add and self.menu_item:
            self.on_add(self.menu_item)