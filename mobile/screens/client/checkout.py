"""
Écran de finalisation de commande
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import ObjectProperty, StringProperty, BooleanProperty
from kivy.lang import Builder
from kivy.app import App
from core.location_service import LocationService

Builder.load_string('''
<CheckoutScreen>:
    name: 'checkout'
    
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
                text: 'Finaliser la commande'
                font_size: dp(18)
                bold: True
                color: 1, 1, 1, 1
                halign: 'center'
                size_hint_x: 0.7
            
            Widget:
                size_hint_x: 0.15
        
        # Contenu
        ScrollView:
            do_scroll_x: False
            
            BoxLayout:
                orientation: 'vertical'
                spacing: dp(20)
                padding: dp(15)
                size_hint_y: None
                height: self.minimum_height
                
                # Section livraison
                Label:
                    text: 'Adresse de livraison'
                    font_size: dp(16)
                    bold: True
                    color: 0, 0, 0, 1
                    halign: 'left'
                    size_hint_y: None
                    height: dp(30)
                    text_size: self.size
                
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(250)
                    
                    TextInput:
                        id: address_input
                        hint_text: 'Adresse complète'
                        multiline: True
                        size_hint_y: None
                        height: dp(80)
                        padding: [dp(10), dp(10)]
                        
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
                    
                    TextInput:
                        id: city_input
                        hint_text: 'Ville'
                        multiline: False
                        size_hint_y: None
                        height: dp(50)
                        padding: [dp(10), dp(10)]
                        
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
                    
                    TextInput:
                        id: postal_code_input
                        hint_text: 'Code postal'
                        multiline: False
                        size_hint_y: None
                        height: dp(50)
                        padding: [dp(10), dp(10)]
                        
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
                    
                    Button:
                        text: '📍 Utiliser ma position actuelle'
                        size_hint_y: None
                        height: dp(45)
                        background_normal: ''
                        background_color: 0.2, 0.6, 1, 0.2
                        color: 0.2, 0.6, 1, 1
                        on_press: root.use_current_location()
                
                # Section contact
                Label:
                    text: 'Coordonnées'
                    font_size: dp(16)
                    bold: True
                    color: 0, 0, 0, 1
                    halign: 'left'
                    size_hint_y: None
                    height: dp(30)
                    text_size: self.size
                
                TextInput:
                    id: phone_input
                    hint_text: 'Numéro de téléphone'
                    multiline: False
                    input_type: 'tel'
                    size_hint_y: None
                    height: dp(50)
                    padding: [dp(10), dp(10)]
                    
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
                
                TextInput:
                    id: notes_input
                    hint_text: 'Instructions de livraison (optionnel)'
                    multiline: True
                    size_hint_y: None
                    height: dp(80)
                    padding: [dp(10), dp(10)]
                    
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
                
                # Section paiement
                Label:
                    text: 'Mode de paiement'
                    font_size: dp(16)
                    bold: True
                    color: 0, 0, 0, 1
                    halign: 'left'
                    size_hint_y: None
                    height: dp(30)
                    text_size: self.size
                
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(150)
                    
                    Button:
                        id: btn_card
                        text: '💳 Carte bancaire'
                        size_hint_y: None
                        height: dp(45)
                        background_normal: ''
                        background_color: 0.2, 0.6, 1, 1
                        on_press: root.select_payment('card')
                    
                    Button:
                        id: btn_cash
                        text: '💵 Espèces'
                        size_hint_y: None
                        height: dp(45)
                        background_normal: ''
                        background_color: 0.9, 0.9, 0.9, 1
                        color: 0, 0, 0, 1
                        on_press: root.select_payment('cash')
                    
                    Button:
                        id: btn_mobile
                        text: '📱 Mobile Money'
                        size_hint_y: None
                        height: dp(45)
                        background_normal: ''
                        background_color: 0.9, 0.9, 0.9, 1
                        color: 0, 0, 0, 1
                        on_press: root.select_payment('mobile_money')
                
                # Résumé
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    padding: dp(15)
                    size_hint_y: None
                    height: dp(200)
                    
                    canvas.before:
                        Color:
                            rgba: 0.95, 0.95, 0.95, 1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                    
                    Label:
                        text: 'Résumé de la commande'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        size_hint_y: None
                        height: dp(30)
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(25)
                        Label:
                            text: 'Sous-total'
                            color: 0.3, 0.3, 0.3, 1
                            halign: 'left'
                        Label:
                            text: root.subtotal_text
                            color: 0, 0, 0, 1
                            halign: 'right'
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(25)
                        Label:
                            text: 'Frais de livraison'
                            color: 0.3, 0.3, 0.3, 1
                            halign: 'left'
                        Label:
                            text: root.delivery_fee_text
                            color: 0, 0, 0, 1
                            halign: 'right'
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(25)
                        Label:
                            text: 'TVA (10%)'
                            color: 0.3, 0.3, 0.3, 1
                            halign: 'left'
                        Label:
                            text: root.tax_text
                            color: 0, 0, 0, 1
                            halign: 'right'
                    
                    Widget:
                        size_hint_y: None
                        height: dp(1)
                        canvas:
                            Color:
                                rgba: 0.8, 0.8, 0.8, 1
                            Rectangle:
                                pos: self.pos
                                size: self.size
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(30)
                        Label:
                            text: 'Total'
                            font_size: dp(18)
                            bold: True
                            color: 0, 0, 0, 1
                            halign: 'left'
                        Label:
                            text: root.total_text
                            font_size: dp(18)
                            bold: True
                            color: 0.2, 0.6, 1, 1
                            halign: 'right'
                
                # Message d'erreur
                Label:
                    text: root.error_message
                    color: 1, 0.2, 0.2, 1
                    font_size: dp(13)
                    size_hint_y: None
                    height: dp(40) if root.error_message else 0
                    opacity: 1 if root.error_message else 0
                    text_size: self.size
                    halign: 'center'
                
                # Bouton commander
                Button:
                    text: 'Confirmer la commande' if not root.is_loading else 'Commande en cours...'
                    disabled: root.is_loading
                    size_hint_y: None
                    height: dp(55)
                    background_normal: ''
                    background_color: (0.2, 0.8, 0.2, 1) if not root.is_loading else (0.7, 0.7, 0.7, 1)
                    color: 1, 1, 1, 1
                    font_size: dp(16)
                    bold: True
                    on_press: root.place_order()
                    
                    canvas.before:
                        Color:
                            rgba: self.background_color
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                
                Widget:
                    size_hint_y: None
                    height: dp(20)
''')


class CheckoutScreen(Screen):
    """Écran de finalisation de commande"""
    
    payment_method = StringProperty('card')
    error_message = StringProperty('')
    is_loading = BooleanProperty(False)
    
    subtotal_text = StringProperty('0.00 €')
    delivery_fee_text = StringProperty('--')
    tax_text = StringProperty('0.00 €')
    total_text = StringProperty('0.00 €')
    
    current_latitude = ObjectProperty(None)
    current_longitude = ObjectProperty(None)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.location_service = LocationService()
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        app = App.get_running_app()
        
        # Pré-remplir les champs
        if app.user_data:
            self.ids.phone_input.text = app.user_data.get('phone', '')
        
        # Calculer le résumé
        if hasattr(app, 'cart') and not app.cart.is_empty:
            self.subtotal_text = app.cart.formatted_subtotal
            
            # Pour l'instant, frais fixes (sera calculé après saisie de l'adresse)
            self.delivery_fee_text = '-- (sera calculé)'
            
            subtotal = app.cart.subtotal
            tax = subtotal * 0.10
            self.tax_text = f'{tax:.2f} €'
            
            # Total estimé sans frais de livraison
            self.total_text = f'{subtotal + tax:.2f} € + livraison'
    
    def select_payment(self, method):
        """Sélectionne le mode de paiement"""
        self.payment_method = method
        
        # Mettre à jour les couleurs des boutons
        buttons = {
            'card': self.ids.btn_card,
            'cash': self.ids.btn_cash,
            'mobile_money': self.ids.btn_mobile
        }
        
        for key, btn in buttons.items():
            if key == method:
                btn.background_color = (0.2, 0.6, 1, 1)
                btn.color = (1, 1, 1, 1)
            else:
                btn.background_color = (0.9, 0.9, 0.9, 1)
                btn.color = (0, 0, 0, 1)
    
    def use_current_location(self):
        """Utilise la position GPS actuelle"""
        self.location_service.request_permissions()
        
        # Démarrer le GPS
        def on_location(lat, lon):
            self.current_latitude = lat
            self.current_longitude = lon
            
            # Remplir les champs (géocodage inversé serait idéal ici)
            self.ids.address_input.text = f'Position GPS: {lat:.4f}, {lon:.4f}'
            self.ids.city_input.text = 'Antananarivo'  # Par défaut
            
            # Arrêter le GPS
            self.location_service.stop()
        
        self.location_service.start(on_location=on_location)
    
    def place_order(self):
        """Passe la commande"""
        # Validation
        address = self.ids.address_input.text.strip()
        city = self.ids.city_input.text.strip()
        postal_code = self.ids.postal_code_input.text.strip()
        phone = self.ids.phone_input.text.strip()
        notes = self.ids.notes_input.text.strip()
        
        if not address:
            self.error_message = "L'adresse est requise"
            return
        
        if not city:
            self.error_message = "La ville est requise"
            return
        
        if not phone:
            self.error_message = "Le téléphone est requis"
            return
        
        # Vérifier les coordonnées GPS
        if self.current_latitude is None or self.current_longitude is None:
            # Utiliser des coordonnées par défaut (Antananarivo centre)
            self.current_latitude = -18.8792
            self.current_longitude = 47.5079
        
        self.error_message = ''
        self.is_loading = True
        
        # Préparer les données de commande
        app = App.get_running_app()
        
        order_data = {
            'restaurant_id': app.cart.restaurant_id,
            'delivery_address': address,
            'delivery_city': city,
            'delivery_postal_code': postal_code,
            'delivery_latitude': self.current_latitude,
            'delivery_longitude': self.current_longitude,
            'customer_phone': phone,
            'customer_notes': notes if notes else None,
            'payment_method': self.payment_method,
            'discount': 0,
            'items': app.cart.to_order_items()
        }
        
        # Envoyer la commande
        app.api_client.post(
            '/api/orders/',
            data=order_data,
            success_callback=self.on_order_success,
            error_callback=self.on_order_error
        )
    
    def on_order_success(self, response):
        """Callback après succès de commande"""
        self.is_loading = False
        
        from models.order import Order
        order = Order.from_dict(response)
        
        # Vider le panier
        app = App.get_running_app()
        app.cart.clear()
        
        # Aller vers le tracking
        tracking_screen = self.manager.get_screen('order_tracking')
        tracking_screen.set_order(order)
        self.manager.current = 'order_tracking'
    
    def on_order_error(self, error):
        """Callback en cas d'erreur"""
        self.is_loading = False
        self.error_message = f"Erreur: {error}"
    
    def go_back(self):
        """Retourne au panier"""
        self.manager.current = 'cart'