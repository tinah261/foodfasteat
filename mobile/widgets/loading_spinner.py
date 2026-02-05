"""
Indicateur de chargement
"""
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import StringProperty
from kivy.lang import Builder

Builder.load_string('''
<LoadingSpinner>:
    orientation: 'vertical'
    spacing: dp(10)
    padding: dp(20)
    
    Widget:
        size_hint_y: 0.3
    
    Spinner:
        size_hint: None, None
        size: dp(50), dp(50)
        pos_hint: {'center_x': 0.5}
    
    Label:
        text: root.message
        font_size: dp(14)
        color: 0.5, 0.5, 0.5, 1
        halign: 'center'
        size_hint_y: None
        height: dp(30)
    
    Widget:
        size_hint_y: 0.3
''')


class LoadingSpinner(BoxLayout):
    """Widget de chargement"""
    
    message = StringProperty('Chargement...')
    
    def __init__(self, message='Chargement...', **kwargs):
        super().__init__(**kwargs)
        self.message = message