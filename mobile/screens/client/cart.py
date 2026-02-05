"""
Écran du panier
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import ObjectProperty, NumericProperty, StringProperty
from kivy.lang import Builder
from kivy.app import App
from widgets.empty_state import EmptyState

Builder.load_string('''
<CartScreen>:
    name: 'cart'
    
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
                text: 'Mon Panier'
                font_size: dp(20)
                bold: True
                color: 1, 1, 1, 1
                halign: 'center'
                size_hint_x: 0.7
            
            Widget:
                size_hint_x: 0.15
        
        # Contenu
        BoxLayout:
            id: content_container
            orientation: 'vertical'
''')


class CartScreen(Screen):
    """Écran du panier"""
    
    cart = ObjectProperty(None)
    subtotal = NumericProperty(0)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        app = App.get_running_app()
        
        if hasattr(app, 'cart'):
            self.cart = app.cart
        else:
            from models.cart import Cart
            app.cart = Cart()
            self.cart = app.cart
        
        self.refresh_cart()
    
    def refresh_cart(self):
        """Rafraîchit l'affichage du panier"""
        container = self.ids.content_container
        container.clear_widgets()
        
        if self.cart.is_empty:
            self.show_empty()
        else:
            self.show_cart_items()
    
    def show_empty(self):
        """Affiche l'état vide"""
        container = self.ids.content_container
        
        empty = EmptyState(
            icon='🛒',
            title='Panier vide',
            message='Ajoutez des articles pour commencer'
        )
        container.add_widget(empty)
        
        from widgets.custom_button import CustomButton
        btn = CustomButton(
            text='Voir les restaurants',
            size_hint=(0.8, None),
            height=50,
            pos_hint={'center_x': 0.5}
        )
        btn.bind(on_press=lambda x: self.go_to_restaurants())
        container.add_widget(btn)
    
    def show_cart_items(self):
        """Affiche les articles du panier"""
        from kivy.uix.scrollview import ScrollView
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        from widgets.custom_button import CustomButton
        
        container = self.ids.content_container
        
        main_layout = BoxLayout(orientation='vertical')
        
        # Restaurant
        restaurant_box = BoxLayout(
            size_hint_y=None,
            height=50,
            padding=15
        )
        restaurant_box.add_widget(Label(
            text=f'Restaurant: {self.cart.restaurant_name}',
            font_size=16,
            bold=True,
            color=(0, 0, 0, 1),
            halign='left',
            text_size=(None, None)
        ))
        main_layout.add_widget(restaurant_box)
        
        # Liste des items
        scroll = ScrollView()
        items_layout = BoxLayout(
            orientation='vertical',
            spacing=10,
            padding=15,
            size_hint_y=None
        )
        items_layout.bind(minimum_height=items_layout.setter('height'))
        
        for i, item in enumerate(self.cart.items):
            item_box = self.create_cart_item_widget(item, i)
            items_layout.add_widget(item_box)
        
        scroll.add_widget(items_layout)
        main_layout.add_widget(scroll)
        
        # Résumé
        summary_box = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=150,
            padding=15,
            spacing=10
        )
        
        summary_box.canvas.before.clear()
        from kivy.graphics import Color, Rectangle
        with summary_box.canvas.before:
            Color(0.95, 0.95, 0.95, 1)
            Rectangle(pos=summary_box.pos, size=summary_box.size)
        
        # Sous-total
        subtotal_box = BoxLayout(size_hint_y=None, height=30)
        subtotal_box.add_widget(Label(
            text='Sous-total',
            color=(0, 0, 0, 1),
            halign='left'
        ))
        subtotal_box.add_widget(Label(
            text=self.cart.formatted_subtotal,
            color=(0, 0, 0, 1),
            halign='right'
        ))
        summary_box.add_widget(subtotal_box)
        
        # Bouton commander
        btn_checkout = CustomButton(
            text=f'Commander ({self.cart.formatted_subtotal})',
            btn_type='success'
        )
        btn_checkout.bind(on_press=lambda x: self.go_to_checkout())
        summary_box.add_widget(btn_checkout)
        
        main_layout.add_widget(summary_box)
        
        container.add_widget(main_layout)
    
    def create_cart_item_widget(self, item, index):
        """Crée un widget pour un item du panier"""
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        
        item_box = BoxLayout(
            size_hint_y=None,
            height=100,
            padding=10,
            spacing=10
        )
        
        item_box.canvas.before.clear()
        from kivy.graphics import Color, RoundedRectangle, Line
        with item_box.canvas.before:
            Color(1, 1, 1, 1)
            RoundedRectangle(pos=item_box.pos, size=item_box.size, radius=[10])
            Color(0.9, 0.9, 0.9, 1)
            Line(
                rounded_rectangle=(item_box.x, item_box.y, item_box.width, item_box.height, 10),
                width=1
            )
        
        # Info
        info_box = BoxLayout(
            orientation='vertical',
            size_hint_x=0.5
        )
        info_box.add_widget(Label(
            text=item.name,
            font_size=14,
            bold=True,
            color=(0, 0, 0, 1),
            halign='left',
            valign='top',
            text_size=(None, None)
        ))
        info_box.add_widget(Label(
            text=f'{item.price:.2f} €',
            font_size=12,
            color=(0.2, 0.6, 1, 1),
            halign='left',
            valign='bottom',
            text_size=(None, None)
        ))
        item_box.add_widget(info_box)
        
        # Quantité
        qty_box = BoxLayout(
            size_hint_x=0.35,
            spacing=5
        )
        
        btn_minus = Button(
            text='-',
            size_hint_x=0.3,
            background_normal='',
            background_color=(1, 0.2, 0.2, 1)
        )
        btn_minus.bind(on_press=lambda x: self.decrease_quantity(index))
        
        qty_label = Label(
            text=str(item.quantity),
            size_hint_x=0.4,
            color=(0, 0, 0, 1)
        )
        
        btn_plus = Button(
            text='+',
            size_hint_x=0.3,
            background_normal='',
            background_color=(0.2, 0.8, 0.2, 1)
        )
        btn_plus.bind(on_press=lambda x: self.increase_quantity(index))
        
        qty_box.add_widget(btn_minus)
        qty_box.add_widget(qty_label)
        qty_box.add_widget(btn_plus)
        
        item_box.add_widget(qty_box)
        
        # Supprimer
        btn_delete = Button(
            text='🗑️',
            size_hint_x=0.15,
            background_color=(0, 0, 0, 0)
        )
        btn_delete.bind(on_press=lambda x: self.remove_item(index))
        item_box.add_widget(btn_delete)
        
        return item_box
    
    def increase_quantity(self, index):
        """Augmente la quantité"""
        self.cart.update_quantity(index, self.cart.items[index].quantity + 1)
        self.refresh_cart()
    
    def decrease_quantity(self, index):
        """Diminue la quantité"""
        current_qty = self.cart.items[index].quantity
        if current_qty > 1:
            self.cart.update_quantity(index, current_qty - 1)
        else:
            self.remove_item(index)
        self.refresh_cart()
    
    def remove_item(self, index):
        """Supprime un item"""
        self.cart.remove_item(index)
        self.refresh_cart()
    
    def go_to_checkout(self):
        """Va vers la page de commande"""
        self.manager.current = 'checkout'
    
    def go_to_restaurants(self):
        """Retourne aux restaurants"""
        self.manager.current = 'client_home'
    
    def go_back(self):
        """Retourne en arrière"""
        self.manager.current = 'restaurant_detail'