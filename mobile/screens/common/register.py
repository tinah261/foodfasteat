"""
Écran d'inscription
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty, BooleanProperty
from kivy.lang import Builder
from kivy.app import App
from utils.validators import Validators

Builder.load_string('''
<RegisterScreen>:
    name: 'register'
    
    FloatLayout:
        # Fond
        canvas.before:
            Color:
                rgba: 0.95, 0.95, 0.95, 1
            Rectangle:
                pos: self.pos
                size: self.size
        
        # Bouton retour
        Button:
            text: '← Retour'
            size_hint: None, None
            size: dp(100), dp(40)
            pos: dp(10), root.height - dp(50)
            background_color: 0, 0, 0, 0
            color: 0.2, 0.6, 1, 1
            on_press: root.go_back()
        
        ScrollView:
            do_scroll_x: False
            
            BoxLayout:
                orientation: 'vertical'
                spacing: dp(15)
                padding: dp(20)
                size_hint_y: None
                height: self.minimum_height
                
                # Espace en haut
                Widget:
                    size_hint_y: None
                    height: dp(60)
                
                # Titre
                Label:
                    text: 'Inscription'
                    font_size: dp(28)
                    bold: True
                    color: 0.2, 0.6, 1, 1
                    size_hint_y: None
                    height: dp(40)
                
                Label:
                    text: 'Créez votre compte'
                    font_size: dp(14)
                    color: 0.5, 0.5, 0.5, 1
                    size_hint_y: None
                    height: dp(30)
                
                Widget:
                    size_hint_y: None
                    height: dp(10)
                
                # Champ nom complet
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(5)
                    size_hint_y: None
                    height: dp(80)
                    
                    Label:
                        text: 'Nom complet *'
                        font_size: dp(14)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    TextInput:
                        id: fullname_input
                        hint_text: 'Ex: Jean Dupont'
                        multiline: False
                        size_hint_y: None
                        height: dp(50)
                        padding: [dp(15), dp(15)]
                        font_size: dp(16)
                        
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
                
                # Champ email
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(5)
                    size_hint_y: None
                    height: dp(80)
                    
                    Label:
                        text: 'Email *'
                        font_size: dp(14)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    TextInput:
                        id: email_input
                        hint_text: 'exemple@email.com'
                        multiline: False
                        input_type: 'mail'
                        size_hint_y: None
                        height: dp(50)
                        padding: [dp(15), dp(15)]
                        font_size: dp(16)
                        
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
                
                # Champ username
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(5)
                    size_hint_y: None
                    height: dp(80)
                    
                    Label:
                        text: "Nom d'utilisateur *"
                        font_size: dp(14)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    TextInput:
                        id: username_input
                        hint_text: "Choisissez un nom d'utilisateur"
                        multiline: False
                        size_hint_y: None
                        height: dp(50)
                        padding: [dp(15), dp(15)]
                        font_size: dp(16)
                        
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
                
                # Champ téléphone
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(5)
                    size_hint_y: None
                    height: dp(80)
                    
                    Label:
                        text: 'Téléphone *'
                        font_size: dp(14)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    TextInput:
                        id: phone_input
                        hint_text: '+261 XX XXX XXXX'
                        multiline: False
                        input_type: 'tel'
                        size_hint_y: None
                        height: dp(50)
                        padding: [dp(15), dp(15)]
                        font_size: dp(16)
                        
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
                        text: 'Mot de passe *'
                        font_size: dp(14)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    TextInput:
                        id: password_input
                        hint_text: 'Minimum 6 caractères'
                        password: True
                        multiline: False
                        size_hint_y: None
                        height: dp(50)
                        padding: [dp(15), dp(15)]
                        font_size: dp(16)
                        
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
                
                # Sélecteur de rôle
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(5)
                    size_hint_y: None
                    height: dp(80)
                    
                    Label:
                        text: 'Je suis un(e) *'
                        font_size: dp(14)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    Spinner:
                        id: role_spinner
                        text: 'Client'
                        values: ['Client', 'Restaurant', 'Livreur']
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 1, 1, 1, 1
                        color: 0, 0, 0, 1
                        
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
                    height: dp(40) if root.error_message else 0
                    opacity: 1 if root.error_message else 0
                    text_size: self.size
                    halign: 'center'
                
                # Bouton d'inscription
                Button:
                    text: "S'inscrire" if not root.is_loading else 'Inscription...'
                    disabled: root.is_loading
                    size_hint_y: None
                    height: dp(50)
                    background_normal: ''
                    background_color: (0.2, 0.6, 1, 1) if not root.is_loading else (0.7, 0.7, 0.7, 1)
                    color: 1, 1, 1, 1
                    font_size: dp(16)
                    bold: True
                    on_press: root.on_register()
                    
                    canvas.before:
                        Color:
                            rgba: self.background_color
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                
                Widget:
                    size_hint_y: None
                    height: dp(40)
''')


class RegisterScreen(Screen):
    """Écran d'inscription"""
    
    error_message = StringProperty('')
    is_loading = BooleanProperty(False)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    def on_register(self):
        """Gère l'inscription"""
        # Récupérer les valeurs
        fullname = self.ids.fullname_input.text.strip()
        email = self.ids.email_input.text.strip()
        username = self.ids.username_input.text.strip()
        phone = self.ids.phone_input.text.strip()
        password = self.ids.password_input.text.strip()
        role_text = self.ids.role_spinner.text
        
        # Mapper le rôle
        role_map = {
            'Client': 'client',
            'Restaurant': 'restaurant',
            'Livreur': 'courier'
        }
        role = role_map.get(role_text, 'client')
        
        # Validation
        if not fullname:
            self.error_message = "Le nom complet est requis"
            return
        
        if not email:
            self.error_message = "L'email est requis"
            return
        
        if not Validators.validate_email(email):
            self.error_message = "Email invalide"
            return
        
        if not username:
            self.error_message = "Le nom d'utilisateur est requis"
            return
        
        if len(username) < 3:
            self.error_message = "Le nom d'utilisateur doit contenir au moins 3 caractères"
            return
        
        if not phone:
            self.error_message = "Le téléphone est requis"
            return
        
        if not Validators.validate_phone(phone):
            self.error_message = "Numéro de téléphone invalide"
            return
        
        is_valid, error = Validators.validate_password(password)
        if not is_valid:
            self.error_message = error
            return
        
        # Réinitialiser l'erreur
        self.error_message = ''
        self.is_loading = True
        
        # Préparer les données
        user_data = {
            'email': email,
            'username': username,
            'password': password,
            'full_name': fullname,
            'phone': phone,
            'role': role
        }
        
        # Appeler l'API via l'app
        app = App.get_running_app()
        app.register(user_data, self.on_register_callback)
    
    def on_register_callback(self, success, response):
        """Callback après tentative d'inscription"""
        self.is_loading = False
        
        if not success:
            error = response if isinstance(response, str) else response.get('error', 'Erreur d\'inscription')
            self.error_message = error
        else:
            # Succès - afficher message et retourner au login
            from kivy.uix.popup import Popup
            from kivy.uix.label import Label
            from kivy.uix.button import Button
            from kivy.uix.boxlayout import BoxLayout
            
            content = BoxLayout(orientation='vertical', spacing=10, padding=10)
            content.add_widget(Label(
                text='Inscription réussie !\nVous pouvez maintenant vous connecter.',
                halign='center'
            ))
            
            btn = Button(text='OK', size_hint_y=None, height=50)
            content.add_widget(btn)
            
            popup = Popup(
                title='Succès',
                content=content,
                size_hint=(0.8, 0.4)
            )
            
            btn.bind(on_press=lambda x: self.on_success_ok(popup))
            popup.open()
    
    def on_success_ok(self, popup):
        """Ferme le popup et retourne au login"""
        popup.dismiss()
        self.go_back()
    
    def go_back(self):
        """Retourne à l'écran de connexion"""
        self.manager.current = 'login'
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        # Réinitialiser les champs
        self.ids.fullname_input.text = ''
        self.ids.email_input.text = ''
        self.ids.username_input.text = ''
        self.ids.phone_input.text = ''
        self.ids.password_input.text = ''
        self.ids.role_spinner.text = 'Client'
        self.error_message = ''
        self.is_loading = False