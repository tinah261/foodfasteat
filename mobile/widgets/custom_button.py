"""
Bouton personnalisé
"""
from kivy.uix.button import Button
from kivy.properties import ListProperty, NumericProperty
from kivy.lang import Builder

Builder.load_string('''
<CustomButton>:
    size_hint_y: None
    height: dp(50)
    background_normal: ''
    background_color: root.btn_color
    color: root.text_color
    font_size: dp(16)
    bold: True
    
    canvas.before:
        Color:
            rgba: root.btn_color if not self.disabled else [0.7, 0.7, 0.7, 1]
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [root.border_radius]
''')


class CustomButton(Button):
    """Bouton personnalisé avec design uniforme"""
    
    btn_color = ListProperty([0.2, 0.6, 1, 1])  # Bleu par défaut
    text_color = ListProperty([1, 1, 1, 1])  # Blanc
    border_radius = NumericProperty(10)
    
    def __init__(self, **kwargs):
        # Extraire les propriétés custom avant d'appeler super
        btn_type = kwargs.pop('btn_type', 'primary')
        
        super().__init__(**kwargs)
        
        # Appliquer le type de bouton
        self.set_type(btn_type)
    
    def set_type(self, btn_type: str):
        """Définit le type de bouton"""
        types = {
            'primary': ([0.2, 0.6, 1, 1], [1, 1, 1, 1]),      # Bleu
            'success': ([0.2, 0.8, 0.2, 1], [1, 1, 1, 1]),     # Vert
            'danger': ([1, 0.2, 0.2, 1], [1, 1, 1, 1]),        # Rouge
            'warning': ([1, 0.7, 0, 1], [0, 0, 0, 1]),         # Orange
            'secondary': ([0.5, 0.5, 0.5, 1], [1, 1, 1, 1]),   # Gris
            'outline': ([1, 1, 1, 1], [0.2, 0.6, 1, 1])        # Outline
        }
        
        if btn_type in types:
            self.btn_color, self.text_color = types[btn_type]