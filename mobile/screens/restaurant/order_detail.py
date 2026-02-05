"""
Écran détails de commande restaurant
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import ObjectProperty, StringProperty, ListProperty, BooleanProperty
from kivy.lang import Builder
from kivy.app import App
from models.order import Order

Builder.load_string('''
<RestaurantOrderDetailScreen>:
    name: 'restaurant_order_detail'
    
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
                text: f'Commande #{root.order_number}'
                font_size: dp(18)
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
                spacing: dp(15)
                padding: dp(15)
                size_hint_y: None
                height: self.minimum_height
                
                # Statut actuel
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(5)
                    size_hint_y: None
                    height: dp(80)
                    
                    Label:
                        text: 'Statut'
                        font_size: dp(14)
                        color: 0.5, 0.5, 0.5, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(50)
                        padding: dp(15)
                        
                        canvas.before:
                            Color:
                                rgba: root.status_color
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(25)]
                        
                        Label:
                            text: root.status_label
                            font_size: dp(16)
                            bold: True
                            color: 1, 1, 1, 1
                
                # Informations client
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    padding: dp(15)
                    size_hint_y: None
                    height: dp(150)
                    
                    canvas.before:
                        Color:
                            rgba: 0.95, 0.95, 0.95, 1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                    
                    Label:
                        text: 'Informations client'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
                    Label:
                        text: f'📍 {root.delivery_address}'
                        font_size: dp(13)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(40)
                        text_size: self.size
                    
                    Label:
                        text: f'📞 {root.customer_phone}'
                        font_size: dp(13)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                    
                    Label:
                        text: f'📏 Distance: {root.delivery_distance}'
                        font_size: dp(13)
                        color: 0.3, 0.3, 0.3, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                
                # Articles commandés
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(250)
                    
                    Label:
                        text: 'Articles commandés'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
                    BoxLayout:
                        id: items_container
                        orientation: 'vertical'
                        spacing: dp(5)
                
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
                        text: 'Résumé'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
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
                            text: 'Livraison'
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
                            text: 'TVA'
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
                    
                    Label:
                        text: f'Paiement: {root.payment_method}'
                        font_size: dp(13)
                        color: 0.5, 0.5, 0.5, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(25)
                        text_size: self.size
                
                # Actions
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(230)
                    
                    Label:
                        text: 'Actions'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
                    Button:
                        text: 'Confirmer la commande'
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 0.2, 0.6, 1, 1
                        font_size: dp(15)
                        disabled: root.order.status != 'pending' if root.order else True
                        on_press: root.update_status('confirmed')
                    
                    Button:
                        text: 'Commencer la préparation'
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 0.5, 0.5, 1, 1
                        font_size: dp(15)
                        disabled: root.order.status != 'confirmed' if root.order else True
                        on_press: root.update_status('preparing')
                    
                    Button:
                        text: 'Marquer comme prête'
                        size_hint_y: None
                        height: dp(50)
                        background_normal: ''
                        background_color: 0.2, 0.8, 0.2, 1
                        font_size: dp(15)
                        disabled: root.order.status != 'preparing' if root.order else True
                        on_press: root.update_status('ready')
                
                Widget:
                    size_hint_y: None
                    height: dp(20)
''')


class RestaurantOrderDetailScreen(Screen):
    """Écran détails de commande restaurant"""
    
    order = ObjectProperty(None)
    order_number = StringProperty('')
    status_label = StringProperty('')
    status_color = ListProperty([0.5, 0.5, 0.5, 1])
    delivery_address = StringProperty('')
    customer_phone = StringProperty('')
    delivery_distance = StringProperty('')
    subtotal_text = StringProperty('')
    delivery_fee_text = StringProperty('')
    tax_text = StringProperty('')
    total_text = StringProperty('')
    payment_method = StringProperty('')
    is_updating = BooleanProperty(False)
    
    def set_order(self, order: Order):
        """Définit la commande à afficher"""
        self.order = order
        self.update_display()
    
    def update_display(self):
        """Met à jour l'affichage"""
        if not self.order:
            return
        
        self.order_number = self.order.order_number
        self.status_label = self.order.status_label
        
        from config.constants import ORDER_STATUS_COLORS, PAYMENT_METHOD_LABELS
        self.status_color = ORDER_STATUS_COLORS.get(self.order.status, [0.5, 0.5, 0.5, 1])
        
        self.delivery_address = self.order.delivery_address
        self.customer_phone = self.order.customer_phone
        self.delivery_distance = self.order.formatted_distance
        
        self.subtotal_text = self.order.formatted_subtotal
        self.delivery_fee_text = self.order.formatted_delivery_fee
        self.tax_text = self.order.formatted_tax
        self.total_text = self.order.formatted_total
        
        self.payment_method = PAYMENT_METHOD_LABELS.get(
            self.order.payment_method,
            self.order.payment_method
        )
        
        # Afficher les items
        self.show_items()
    
    def show_items(self):
        """Affiche les items de la commande"""
        container = self.ids.items_container
        container.clear_widgets()
        
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        
        for item in self.order.items:
            item_box = BoxLayout(
                size_hint_y=None,
                height=50,
                spacing=10
            )
            
            # Nom et quantité
            item_box.add_widget(Label(
                text=f'{item.quantity}x {item.name}',
                font_size=14,
                color=(0, 0, 0, 1),
                halign='left',
                valign='middle',
                text_size=(None, None)
            ))
            
            # Prix
            item_box.add_widget(Label(
                text=item.formatted_subtotal,
                font_size=14,
                bold=True,
                color=(0.2, 0.6, 1, 1),
                halign='right',
                valign='middle',
                size_hint_x=0.3,
                text_size=(None, None)
            ))
            
            container.add_widget(item_box)
            
            # Instructions spéciales
            if item.special_instructions:
                inst_label = Label(
                    text=f'Note: {item.special_instructions}',
                    font_size=12,
                    italic=True,
                    color=(0.5, 0.5, 0.5, 1),
                    halign='left',
                    size_hint_y=None,
                    height=25,
                    text_size=(None, None)
                )
                container.add_widget(inst_label)
    
    def update_status(self, new_status):
        """Met à jour le statut de la commande"""
        if self.is_updating:
            return
        
        self.is_updating = True
        
        app = App.get_running_app()
        app.api_client.patch(
            f'/api/orders/{self.order.id}/status',
            data={'status': new_status},
            success_callback=self.on_status_updated,
            error_callback=self.on_update_error
        )
    
    def on_status_updated(self, response):
        """Callback après mise à jour du statut"""
        self.is_updating = False
        
        # Mettre à jour la commande
        self.order = Order.from_dict(response)
        self.update_display()
        
        # Afficher un message
        from kivy.uix.label import Label
        from kivy.animation import Animation
        
        msg = Label(
            text=f'Statut mis à jour: {self.order.status_label}',
            size_hint=(None, None),
            size=(300, 50),
            pos=(self.width / 2 - 150, self.height - 150),
            color=(1, 1, 1, 1)
        )
        
        from kivy.graphics import Color, RoundedRectangle
        with msg.canvas.before:
            Color(0.2, 0.8, 0.2, 0.9)
            RoundedRectangle(pos=msg.pos, size=msg.size, radius=[10])
        
        self.add_widget(msg)
        
        anim = Animation(opacity=0, duration=2)
        anim.bind(on_complete=lambda *args: self.remove_widget(msg))
        anim.start(msg)
    
    def on_update_error(self, error):
        """Callback en cas d'erreur"""
        self.is_updating = False
        
        from kivy.uix.popup import Popup
        from kivy.uix.label import Label
        
        popup = Popup(
            title='Erreur',
            content=Label(text=f'Erreur: {error}'),
            size_hint=(0.8, 0.3)
        )
        popup.open()
    
    def go_back(self):
        """Retourne à la liste"""
        self.manager.current = 'restaurant_orders'