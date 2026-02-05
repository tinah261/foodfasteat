"""
État vide (aucun résultat)
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty
from kivy.lang import Builder

Builder.load_string('''
<EmptyState>:
    orientation: 'vertical'
    spacing: dp(20)
    padding: dp(40)
    
    Widget:
        size_hint_y: 0.2
    
    Label:
        text: root.icon
        font_size: dp(80)
        size_hint_y: None
        height: dp(100)
    
    Label:
        text: root.title
        font_size: dp(18)
        bold: True
        color: 0.3, 0.3, 0.3, 1
        halign: 'center'
        size_hint_y: None
        height: dp(30)
    
    Label:
        text: root.message
        font_size: dp(14)
        color: 0.5, 0.5, 0.5, 1
        halign: 'center'
        text_size: self.size
        size_hint_y: None
        height: dp(60)
    
    Widget:
        size_hint_y: 0.2
''')


class EmptyState(BoxLayout):
    """Widget pour afficher un état vide"""
    
    icon = StringProperty('📭')
    title = StringProperty('Aucun résultat')
    message = StringProperty('Rien à afficher pour le moment')
    
    def __init__(self, icon='📭', title='Aucun résultat', message='', **kwargs):
        super().__init__(**kwargs)
        self.icon = icon
        self.title = title
        self.message = message