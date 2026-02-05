"""
Écran de démarrage (Splash Screen)
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty
from kivy.clock import Clock
from kivy.lang import Builder

Builder.load_string('''
<SplashScreen>:
    name: 'splash'
    
    FloatLayout:
        canvas.before:
            Color:
                rgba: 0.2, 0.6, 1, 1  # Bleu
            Rectangle:
                pos: self.pos
                size: self.size
        
        BoxLayout:
            orientation: 'vertical'
            spacing: dp(30)
            padding: dp(40)
            
            Widget:
                size_hint_y: 0.3
            
            # Logo
            AsyncImage:
                source: 'assets/images/logo.png'
                size_hint: None, None
                size: dp(150), dp(150)
                pos_hint: {'center_x': 0.5}
                allow_stretch: True
            
            # Nom de l'app
            Label:
                text: 'Food Delivery'
                font_size: dp(32)
                bold: True
                color: 1, 1, 1, 1
                size_hint_y: None
                height: dp(50)
            
            # Tagline
            Label:
                text: 'Livraison rapide à votre porte'
                font_size: dp(14)
                color: 1, 1, 1, 0.8
                size_hint_y: None
                height: dp(30)
            
            Widget:
                size_hint_y: 0.2
            
            # Spinner de chargement
            Spinner:
                size_hint: None, None
                size: dp(40), dp(40)
                pos_hint: {'center_x': 0.5}
            
            Label:
                text: root.status_text
                font_size: dp(12)
                color: 1, 1, 1, 0.7
                size_hint_y: None
                height: dp(30)
            
            Widget:
                size_hint_y: 0.3
''')


class SplashScreen(Screen):
    """Écran de démarrage"""
    
    status_text = StringProperty('Chargement...')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        # Simuler un chargement
        Clock.schedule_once(self.check_auth, 2)
    
    def check_auth(self, dt):
        """Vérifie l'authentification"""
        self.status_text = 'Vérification...'
        
        # L'app principale gère la redirection
        # via _check_auth_status dans main.py