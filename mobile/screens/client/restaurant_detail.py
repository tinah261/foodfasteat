"""
Écran de détails d'un restaurant
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import ObjectProperty, ListProperty
from kivy.lang import Builder
from kivy.app import App
from models.restaurant import Restaurant
from models.menu import MenuItem
from widgets.menu_item_card import MenuItemCard
from widgets.loading_spinner import LoadingSpinner
from widgets.empty_state import EmptyState

Builder.load_string('''
<RestaurantDetailScreen>:
    name: 'restaurant_detail'
    
    BoxLayout:
        orientation: 'vertical'
        
        # Header avec image de couverture
        BoxLayout:
            size_hint_y: None
            height: dp(200)
            orientation: 'vertical'
            
            # Image de couverture
            AsyncImage:
                source: root.restaurant.cover_url if root.restaurant else ''
                size_hint_y: 0.7
                allow_stretch: True
                keep_ratio: False
            
            # Infos du restaurant
            BoxLayout:
                size_hint_y: 0.3
                padding: dp(15)
                spacing: dp(10)
                
                canvas.before:
                    Color:
                        rgba: 1, 1, 1, 1
                    Rectangle:
                        pos: self.pos
                        size: self.size
                
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(3)
                    
                    Label:
                        text: root.restaurant.name if root.restaurant else ''
                        font_size: dp(18)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        text_size: self.size
                    
                    Label:
                        text: root.restaurant.cuisine_type if root.restaurant else ''
                        font_size: dp(13)
                        color: 0.5, 0.5, 0.5, 1
                        halign: 'left'
                        text_size: self.size
                    
                    Label:
                        text: root.restaurant.rating_stars if root.restaurant else ''
                        font_size: dp(14)
                        color: 1, 0.7, 0, 1
                        halign: 'left'
        
        # Bouton retour
        Button:
            text: '← Retour'
            size_hint: None, None
            size: dp(100), dp(40)
            pos: dp(10), root.height - dp(50)
            background_color: 0.2, 0.6, 1, 1
            color: 1, 1, 1, 1
            on_press: root.go_back()
        
        # Filtres de catégories
        ScrollView:
            size_hint_y: None
            height: dp(50)
            do_scroll_y: False
            
            BoxLayout:
                size_hint_x: None
                width: self.minimum_width
                spacing: dp(10)
                padding: [dp(15), 0]
                
                Button:
                    text: 'Tous'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.2, 0.6, 1, 1
                    on_press: root.filter_menu('all')
                
                Button:
                    text: 'Pizza'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_menu('Pizza')
                
                Button:
                    text: 'Entrée'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_menu('Entrée')
                
                Button:
                    text: 'Dessert'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_menu('Dessert')
                
                Button:
                    text: 'Boisson'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_menu('Boisson')
        
        # Contenu (menu)
        BoxLayout:
            id: menu_container
            orientation: 'vertical'
        
        # Bouton panier fixe en bas
        Button:
            text: f'Voir le panier ({root.cart_count} articles)'
            size_hint_y: None
            height: dp(50)
            background_normal: ''
            background_color: 0.2, 0.8, 0.2, 1
            color: 1, 1, 1, 1
            font_size: dp(16)
            bold: True
            on_press: root.go_to_cart()
            opacity: 1 if root.cart_count > 0 else 0
            disabled: root.cart_count == 0
''')


class RestaurantDetailScreen(Screen):
    """Écran de détails d'un restaurant"""
    
    restaurant = ObjectProperty(None)
    menu_items = ListProperty([])
    filtered_menu_items = ListProperty([])
    cart_count = ObjectProperty(0)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_category = 'all'
    
    def set_restaurant(self, restaurant: Restaurant):
        """Définit le restaurant à afficher"""
        self.restaurant = restaurant
        self.load_menu()
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        self.update_cart_count()
    
    def load_menu(self):
        """Charge le menu du restaurant"""
        if not self.restaurant:
            return
        
        self.show_loading()
        
        app = App.get_running_app()
        app.api_client.get(
            f'/api/menu/restaurants/{self.restaurant.id}/menu',
            params={'is_available': True},
            success_callback=self.on_menu_loaded,
            error_callback=self.on_load_error
        )
    
    def on_menu_loaded(self, response):
        """Callback après chargement du menu"""
        items = response.get('items', [])
        self.menu_items = [MenuItem.from_dict(item) for item in items]
        self.filtered_menu_items = self.menu_items.copy()
        self.show_menu()
    
    def on_load_error(self, error):
        """Callback en cas d'erreur"""
        self.show_error(f"Erreur: {error}")
    
    def show_loading(self):
        """Affiche le spinner"""
        container = self.ids.menu_container
        container.clear_widgets()
        
        spinner = LoadingSpinner(message='Chargement du menu...')
        container.add_widget(spinner)
    
    def show_menu(self):
        """Affiche le menu"""
        container = self.ids.menu_container
        container.clear_widgets()
        
        if not self.filtered_menu_items:
            empty = EmptyState(
                icon='🍽️',
                title='Menu vide',
                message='Aucun plat disponible dans cette catégorie'
            )
            container.add_widget(empty)
            return
        
        from kivy.uix.scrollview import ScrollView
        from kivy.uix.boxlayout import BoxLayout
        
        scroll = ScrollView()
        list_layout = BoxLayout(
            orientation='vertical',
            spacing=10,
            padding=15,
            size_hint_y=None
        )
        list_layout.bind(minimum_height=list_layout.setter('height'))
        
        for item in self.filtered_menu_items:
            card = MenuItemCard(
                menu_item=item,
                on_add=self.add_to_cart
            )
            list_layout.add_widget(card)
        
        scroll.add_widget(list_layout)
        container.add_widget(scroll)
    
    def show_error(self, message):
        """Affiche une erreur"""
        container = self.ids.menu_container
        container.clear_widgets()
        
        empty = EmptyState(
            icon='⚠️',
            title='Erreur',
            message=message
        )
        container.add_widget(empty)
    
    def filter_menu(self, category):
        """Filtre le menu par catégorie"""
        self.current_category = category
        
        if category == 'all':
            self.filtered_menu_items = self.menu_items.copy()
        else:
            self.filtered_menu_items = [
                item for item in self.menu_items
                if item.category and category.lower() in item.category.lower()
            ]
        
        self.show_menu()
    
    def add_to_cart(self, menu_item: MenuItem):
        """Ajoute un item au panier"""
        app = App.get_running_app()
        
        # Vérifier si c'est le même restaurant
        if hasattr(app, 'cart'):
            if app.cart.restaurant_id and app.cart.restaurant_id != self.restaurant.id:
                # Demander confirmation pour vider le panier
                self.show_change_restaurant_dialog(menu_item)
                return
        else:
            from models.cart import Cart
            app.cart = Cart()
        
        # Définir le restaurant si pas encore fait
        if not app.cart.restaurant_id:
            app.cart.restaurant_id = self.restaurant.id
            app.cart.restaurant_name = self.restaurant.name
        
        # Ajouter l'item
        app.cart.add_item(
            menu_item_id=menu_item.id,
            name=menu_item.name,
            price=menu_item.price
        )
        
        self.update_cart_count()
        
        # Afficher un message
        from kivy.uix.label import Label
        from kivy.animation import Animation
        
        msg = Label(
            text=f'{menu_item.name} ajouté au panier',
            size_hint=(None, None),
            size=(300, 50),
            pos=(self.width / 2 - 150, self.height - 100),
            color=(1, 1, 1, 1)
        )
        msg.canvas.before.clear()
        from kivy.graphics import Color, RoundedRectangle
        with msg.canvas.before:
            Color(0.2, 0.8, 0.2, 0.9)
            RoundedRectangle(pos=msg.pos, size=msg.size, radius=[10])
        
        self.add_widget(msg)
        
        anim = Animation(opacity=0, duration=2)
        anim.bind(on_complete=lambda *args: self.remove_widget(msg))
        anim.start(msg)
    
    def show_change_restaurant_dialog(self, menu_item):
        """Demande confirmation pour changer de restaurant"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        
        content = BoxLayout(orientation='vertical', spacing=10, padding=10)
        content.add_widget(Label(
            text='Vous avez déjà des articles d\'un autre restaurant.\nVoulez-vous vider le panier ?',
            halign='center'
        ))
        
        buttons = BoxLayout(spacing=10, size_hint_y=None, height=50)
        
        btn_cancel = Button(text='Annuler')
        btn_ok = Button(text='Vider le panier', background_color=(1, 0.2, 0.2, 1))
        
        buttons.add_widget(btn_cancel)
        buttons.add_widget(btn_ok)
        content.add_widget(buttons)
        
        popup = Popup(
            title='Changer de restaurant',
            content=content,
            size_hint=(0.8, 0.4)
        )
        
        btn_cancel.bind(on_press=popup.dismiss)
        btn_ok.bind(on_press=lambda x: self.clear_and_add(popup, menu_item))
        
        popup.open()
    
    def clear_and_add(self, popup, menu_item):
        """Vide le panier et ajoute le nouvel item"""
        app = App.get_running_app()
        app.cart.clear()
        popup.dismiss()
        self.add_to_cart(menu_item)
    
    def update_cart_count(self):
        """Met à jour le compteur du panier"""
        app = App.get_running_app()
        if hasattr(app, 'cart'):
            self.cart_count = app.cart.total_items
        else:
            self.cart_count = 0
    
    def go_to_cart(self):
        """Va vers le panier"""
        self.manager.current = 'cart'
    
    def go_back(self):
        """Retourne à la liste des restaurants"""
        self.manager.current = 'client_home'