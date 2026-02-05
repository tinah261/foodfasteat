"""
Widget badge de statut
"""
from kivy.uix.label import Label
from kivy.properties import StringProperty, ListProperty
from kivy.lang import Builder
from config.constants import ORDER_STATUS_LABELS, ORDER_STATUS_COLORS

Builder.load_string('''
<StatusBadge>:
    size_hint: None, None
    size: dp(100), dp(30)
    bold: True
    color: 1, 1, 1, 1
    halign: 'center'
    valign: 'middle'
    
    canvas.before:
        Color:
            rgba: root.badge_color
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(15)]
''')


class StatusBadge(Label):
    """Badge pour afficher un statut"""
    
    status = StringProperty('')
    badge_color = ListProperty([0.5, 0.5, 0.5, 1])
    
    def __init__(self, status='', **kwargs):
        super().__init__(**kwargs)
        self.set_status(status)
    
    def set_status(self, status: str):
        """Définit le statut"""
        self.status = status
        self.text = ORDER_STATUS_LABELS.get(status, status)
        self.badge_color = ORDER_STATUS_COLORS.get(status, [0.5, 0.5, 0.5, 1])