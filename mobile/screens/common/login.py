"""
Écran de connexion
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty, BooleanProperty
from kivy.lang import Builder
from kivy.app import App

Builder.load_string('''
<LoginScreen>:
    name: 'login'
    
    FloatLayout:
        # Fond
        canvas.before:
            Color:
                rgba: 0.95, 0.95, 0.95, 1
            Rectangle:
                pos: self.pos
                size: self.size
        
        ScrollView:
            do_scroll_x: False
            
            BoxLayout:
                orientation: 'vertical'
                spacing: dp(20)
                padding: dp(20)
                size_hint_y: None
                height: self.minimum_height
                
                # Espace en haut
                Widget:
                    size_hint_y: None
                    height: dp(40)
                
                # Logo
                AsyncImage:
                    source: 'assets/images/logo.png'
                    size_hint: None, None
                    size: dp(120), dp(120)
                    pos_hint: {'center_x': 0.5}
                    allow_stretch: True
                
                # Titre
                Label:
                    text: 'Connexion'
                    font_size: dp(28)
                    bold: True
                    color: 0.2, 0.6, 1, 1
                    size_hint_y: None
                    height: dp(40)
                
                Label:
                    text: 'Connectez-vous pour continuer'
                    font_size: dp(14)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: None
                    height: dp(30)
                
                Widget:
                    size_hint_y: None
                    height: dp(20)
                
                # Champ username
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(5)
                    size_hint_y: None
                    height: dp(80)
                    
                    Label:
                        text: "Nom d'utilisateur"
                        font_size: dp(14)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    TextInput:
                        id: username_input
                        hint_text: "Entrez votre nom d'utilisateur"
                        multiline: False
                        size_hint_y: None
                        height: dp(50)
                        padding: [dp(15), dp(15)]
                        font_size: dp(16)
                        on_text_validate: password_input.focus = True
                        
                        canvas.before:
                            Color:
                                rgba: 1, 1, 1, 1
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(10)]
                            Color:
                                rgba: 0.8, 0.8, 0.8, 1
                            Line:
                                rounded_rectangle: self.x, self.y, self.width, self.height, dp(10)
                                width: 1
                
                # Champ password
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(5)
                    size_hint_y: None
                    height: dp(80)
                    
                    Label:
                        text: 'Mot de passe'
                        font_size: dp(14)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    TextInput:
                        id: password_input
                        hint_text: 'Entrez votre mot de passe'
                        password: True
                        multiline: False
                        size_hint_y: None
                        height: dp(50)
                        padding: [dp(15), dp(15)]
                        font_size: dp(16)
                        on_text_validate: root.on_login()
                        
                        canvas.before:
                            Color:
                                rgba: 1, 1, 1, 1
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(10)]
                            Color:
                                rgba: 0.8, 0.8, 0.8, 1
                            Line:
                                rounded_rectangle: self.x, self.y, self.width, self.height, dp(10)
                                width: 1
                
                # Message d'erreur
                Label:
                    id: error_label
                    text: root.error_message
                    color: 1, 0.2, 0.2, 1
                    font_size: dp(12)
                    size_hint_y: None
                    height: dp(30) if root.error_message else 0
                    opacity: 1 if root.error_message else 0
                
                # Bouton de connexion
                Button:
                    text: 'Se connecter' if not root.is_loading else 'Connexion...'
                    disabled: root.is_loading
                    size_hint_y: None
                    height: dp(50)
                    background_normal: ''
                    background_color: (0.2, 0.6, 1, 1) if not root.is_loading else (0.7, 0.7, 0.7, 1)
                    color: 1, 1, 1, 1
                    font_size: dp(16)
                    bold: True
                    on_press: root.on_login()
                    
                    canvas.before:
                        Color:
                            rgba: self.background_color
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                
                # Lien vers inscription
                BoxLayout:
                    size_hint_y: None
                    height: dp(40)
                    
                    Label:
                        text: 'Pas encore de compte ?'
                        font_size: dp(14)
                        color: 0.5, 0.5, 0.5, 1
                    
                    Button:
                        text: "S'inscrire"
                        font_size: dp(14)
                        color: 0.2, 0.6, 1, 1
                        background_color: 0, 0, 0, 0
                        on_press: root.go_to_register()
                
                Widget:
                    size_hint_y: None
                    height: dp(40)
''')


class LoginScreen(Screen):
    """Écran de connexion"""
    
    error_message = StringProperty('')
    is_loading = BooleanProperty(False)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    def on_login(self):
        """Gère la connexion"""
        username = self.ids.username_input.text.strip()
        password = self.ids.password_input.text.strip()
        
        # Validation
        if not username:
            self.error_message = "Veuillez entrer votre nom d'utilisateur"
            return
        
        if not password:
            self.error_message = "Veuillez entrer votre mot de passe"
            return
        
        # Réinitialiser l'erreur
        self.error_message = ''
        self.is_loading = True
        
        # Appeler l'API via l'app
        app = App.get_running_app()
        app.login(username, password, self.on_login_callback)
    
    def on_login_callback(self, success, response):
        """Callback après tentative de connexion"""
        self.is_loading = False
        
        if not success:
            error = response if isinstance(response, str) else response.get('error', 'Erreur de connexion')
            self.error_message = error
        else:
            # Succès - l'app gère la redirection
            pass
    
    def go_to_register(self):
        """Va vers l'écran d'inscription"""
        self.manager.current = 'register'
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        # Réinitialiser les champs
        self.ids.username_input.text = ''
        self.ids.password_input.text = ''
        self.error_message = ''
        self.is_loading = False