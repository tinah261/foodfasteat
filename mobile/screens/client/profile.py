"""
Écran de profil client
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import StringProperty, BooleanProperty
from kivy.lang import Builder
from kivy.app import App

Builder.load_string('''
<ClientProfileScreen>:
    name: 'client_profile'
    
    BoxLayout:
        orientation: 'vertical'
        
        # Header
        BoxLayout:
            size_hint_y: None
            height: dp(60)
            padding: dp(15)
            
            canvas.before:
                Color:
                    rgba: 0.2, 0.6, 1, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
            
            Button:
                text: '←'
                font_size: dp(24)
                size_hint_x: 0.15
                background_color: 0, 0, 0, 0
                color: 1, 1, 1, 1
                on_press: root.go_back()
            
            Label:
                text: 'Mon Profil'
                font_size: dp(20)
                bold: True
                color: 1, 1, 1, 1
                halign: 'center'
                size_hint_x: 0.7
            
            Widget:
                size_hint_x: 0.15
        
        ScrollView:
            do_scroll_x: False
            
            BoxLayout:
                orientation: 'vertical'
                spacing: dp(20)
                padding: dp(15)
                size_hint_y: None
                height: self.minimum_height
                
                # Photo de profil
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(150)
                    
                    AsyncImage:
                        source: 'assets/images/avatar_placeholder.png'
                        size_hint: None, None
                        size: dp(100), dp(100)
                        pos_hint: {'center_x': 0.5}
                        
                        canvas.before:
                            Color:
                                rgba: 0.9, 0.9, 0.9, 1
                            Ellipse:
                                pos: self.pos
                                size: self.size
                    
                    Label:
                        text: root.user_name
                        font_size: dp(18)
                        bold: True
                        color: 0, 0, 0, 1
                        size_hint_y: None
                        height: dp(30)
                
                # Informations
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(200)
                    
                    Label:
                        text: 'Informations personnelles'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(40)
                        
                        Label:
                            text: '📧 Email'
                            color: 0.5, 0.5, 0.5, 1
                            halign: 'left'
                        
                        Label:
                            text: root.user_email
                            color: 0, 0, 0, 1
                            halign: 'right'
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(40)
                        
                        Label:
                            text: '📱 Téléphone'
                            color: 0.5, 0.5, 0.5, 1
                            halign: 'left'
                        
                        Label:
                            text: root.user_phone
                            color: 0, 0, 0, 1
                            halign: 'right'
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(40)
                        
                        Label:
                            text: '👤 Username'
                            color: 0.5, 0.5, 0.5, 1
                            halign: 'left'
                        
                        Label:
                            text: root.user_username
                            color: 0, 0, 0, 1
                            halign: 'right'
                
                # Menu
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(250)
                    
                    Button:
                        text: '📦 Mes commandes'
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 0.95, 0.95, 0.95, 1
                        color: 0, 0, 0, 1
                        halign: 'left'
                        padding: [dp(15), 0]
                        on_press: root.go_to_orders()
                    
                    Button:
                        text: '📍 Adresses sauvegardées'
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 0.95, 0.95, 0.95, 1
                        color: 0, 0, 0, 1
                        halign: 'left'
                        padding: [dp(15), 0]
                        on_press: root.show_coming_soon()
                    
                    Button:
                        text: '⚙️ Paramètres'
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 0.95, 0.95, 0.95, 1
                        color: 0, 0, 0, 1
                        halign: 'left'
                        padding: [dp(15), 0]
                        on_press: root.show_coming_soon()
                    
                    Button:
                        text: 'ℹ️ À propos'
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 0.95, 0.95, 0.95, 1
                        color: 0, 0, 0, 1
                        halign: 'left'
                        padding: [dp(15), 0]
                        on_press: root.show_about()
                
                # Déconnexion
                Button:
                    text: '🚪 Déconnexion'
                    size_hint_y: None
                    height: dp(50)
                    background_normal: ''
                    background_color: 1, 0.2, 0.2, 1
                    color: 1, 1, 1, 1
                    font_size: dp(16)
                    bold: True
                    on_press: root.confirm_logout()
                
                Widget:
                    size_hint_y: None
                    height: dp(20)
''')


class ClientProfileScreen(Screen):
    """Écran de profil client"""
    
    user_name = StringProperty('')
    user_email = StringProperty('')
    user_phone = StringProperty('')
    user_username = StringProperty('')
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        app = App.get_running_app()
        
        if app.user_data:
            self.user_name = app.user_data.get('full_name', '')
            self.user_email = app.user_data.get('email', '')
            self.user_phone = app.user_data.get('phone', '')
            self.user_username = app.user_data.get('username', '')
    
    def go_to_orders(self):
        """Va vers l'historique des commandes"""
        self.manager.current = 'order_history'
    
    def show_coming_soon(self):
        """Affiche un message "Bientôt disponible"""""
        from kivy.uix.popup import Popup
        from kivy.uix.label import Label
        
        popup = Popup(
            title='Bientôt disponible',
            content=Label(text='Cette fonctionnalité sera bientôt disponible'),
            size_hint=(0.8, 0.3)
        )
        popup.open()
    
    def show_about(self):
        """Affiche les informations de l'application"""
        from kivy.uix.popup import Popup
        from kivy.uix.label import Label
        
        content = Label(
            text='Food Delivery v1.0.0\n\nLivraison rapide à domicile\n\n© 2026 Food Delivery',
            halign='center'
        )
        
        popup = Popup(
            title='À propos',
            content=content,
            size_hint=(0.8, 0.4)
        )
        popup.open()
    
    def confirm_logout(self):
        """Demande confirmation pour se déconnecter"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        
        content = BoxLayout(orientation='vertical', spacing=10, padding=10)
        content.add_widget(Label(
            text='Voulez-vous vraiment vous déconnecter ?',
            halign='center'
        ))
        
        buttons = BoxLayout(spacing=10, size_hint_y=None, height=50)
        
        btn_cancel = Button(text='Annuler')
        btn_ok = Button(
            text='Déconnexion',
            background_color=(1, 0.2, 0.2, 1)
        )
        
        buttons.add_widget(btn_cancel)
        buttons.add_widget(btn_ok)
        content.add_widget(buttons)
        
        popup = Popup(
            title='Confirmation',
            content=content,
            size_hint=(0.8, 0.3)
        )
        
        btn_cancel.bind(on_press=popup.dismiss)
        btn_ok.bind(on_press=lambda x: self.logout(popup))
        
        popup.open()
    
    def logout(self, popup):
        """Déconnecte l'utilisateur"""
        popup.dismiss()
        
        app = App.get_running_app()
        app.logout()
    
    def go_back(self):
        """Retourne à l'accueil"""
        self.manager.current = 'client_home'