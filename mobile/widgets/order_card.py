"""
Widget carte de commande
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty, NumericProperty, ObjectProperty, ListProperty
from kivy.lang import Builder
from models.order import Order
from config.constants import ORDER_STATUS_COLORS

Builder.load_string('''
<OrderCard>:
    orientation: 'vertical'
    size_hint_y: None
    height: dp(150)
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
    
    # En-tête
    BoxLayout:
        size_hint_y: 0.3
        spacing: dp(10)
        
        Label:
            text: f'Commande #{root.order_number}'
            font_size: dp(16)
            bold: True
            color: 0, 0, 0, 1
            halign: 'left'
            size_hint_x: 0.6
        
        # Badge de statut
        BoxLayout:
            size_hint_x: 0.4
            
            canvas.before:
                Color:
                    rgba: root.status_color
                RoundedRectangle:
                    pos: self.pos
                    size: self.size
                    radius: [dp(15)]
            
            Label:
                text: root.status_label
                font_size: dp(12)
                bold: True
                color: 1, 1, 1, 1
    
    # Détails
    BoxLayout:
        orientation: 'vertical'
        size_hint_y: 0.5
        spacing: dp(3)
        
        Label:
            text: f'Articles: {root.total_items}'
            font_size: dp(13text: f'Articles: {root.total_items}'
            font_size: dp(13)
            color: 0.3, 0.3, 0.3, 1
            halign: 'left'
            text_size: self.size
        
        Label:
            text: f'Total: {root.total_price}'
            font_size: dp(14)
            bold: True
            color: 0.2, 0.6, 1, 1
            halign: 'left'
            text_size: self.size
        
        Label:
            text: f'Livraison: {root.delivery_address}'
            font_size: dp(12)
            color: 0.3, 0.3, 0.3, 1
            halign: 'left'
            text_size: self.size
            shorten: True
            shorten_from: 'right'
    
    # Date
    Label:
        text: root.created_at_formatted
        font_size: dp(11)
        color: 0.5, 0.5, 0.5, 1
        halign: 'left'
        size_hint_y: 0.2
''')


class OrderCard(BoxLayout):
    """Widget pour afficher une carte de commande"""
    
    order_number = StringProperty('')
    status_label = StringProperty('')
    status_color = ListProperty([0.5, 0.5, 0.5, 1])
    total_items = NumericProperty(0)
    total_price = StringProperty('')
    delivery_address = StringProperty('')
    created_at_formatted = StringProperty('')
    order = ObjectProperty(None)
    
    def __init__(self, order: Order = None, **kwargs):
        super().__init__(**kwargs)
        
        if order:
            self.set_order(order)
    
    def set_order(self, order: Order):
        """Configure la carte avec une commande"""
        self.order = order
        self.order_number = order.order_number
        self.status_label = order.status_label
        self.status_color = ORDER_STATUS_COLORS.get(order.status, [0.5, 0.5, 0.5, 1])
        self.total_items = order.total_items
        self.total_price = order.formatted_total
        self.delivery_address = order.delivery_address
        
        # Formater la date
        from datetime import datetime
        try:
            dt = datetime.fromisoformat(order.created_at.replace('Z', '+00:00'))
            self.created_at_formatted = dt.strftime('%d/%m/%Y à %H:%M')
        except:
            self.created_at_formatted = order.created_at