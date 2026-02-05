"""
Écran de gestion du menu restaurant
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import ListProperty, StringProperty, BooleanProperty, NumericProperty
from kivy.lang import Builder
from kivy.app import App
from models.menu import MenuItem
from widgets.menu_item_card import MenuItemCard
from widgets.loading_spinner import LoadingSpinner
from widgets.empty_state import EmptyState

Builder.load_string('''
<MenuManagementScreen>:
    name: 'menu_management'
    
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
                text: 'Gestion du menu'
                font_size: dp(20)
                bold: True
                color: 1, 1, 1, 1
                halign: 'center'
                size_hint_x: 0.7
            
            Button:
                text: '+'
                font_size: dp(30)
                size_hint_x: 0.15
                background_color: 0, 0, 0, 0
                color: 1, 1, 1, 1
                on_press: root.show_add_item_dialog()
        
        # Filtres par catégorie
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
                    id: btn_all
                    text: 'Tous'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.2, 0.6, 1, 1
                    on_press: root.filter_menu('all')
                
                Button:
                    id: btn_pizza
                    text: 'Pizza'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_menu('Pizza')
                
                Button:
                    id: btn_entree
                    text: 'Entrée'
                    size_hint: None, None
                    size: dp(80), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_menu('Entrée')
                
                Button:
                    id: btn_dessert
                    text: 'Dessert'
                    size_hint: None, None
                    size: dp(90), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_menu('Dessert')
                
                Button:
                    id: btn_boisson
                    text: 'Boisson'
                    size_hint: None, None
                    size: dp(90), dp(35)
                    background_normal: ''
                    background_color: 0.9, 0.9, 0.9, 1
                    color: 0, 0, 0, 1
                    on_press: root.filter_menu('Boisson')
        
        # Contenu
        BoxLayout:
            id: content_container
            orientation: 'vertical'
''')


class MenuManagementScreen(Screen):
    """Écran de gestion du menu"""
    
    menu_items = ListProperty([])
    filtered_items = ListProperty([])
    current_filter = StringProperty('all')
    restaurant_id = NumericProperty(0)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        self.load_restaurant_info()
    
    def load_restaurant_info(self):
        """Charge les infos du restaurant"""
        app = App.get_running_app()
        
        # Récupérer le restaurant de l'utilisateur
        app.api_client.get(
            '/api/restaurants/',
            success_callback=self.on_restaurant_loaded,
            error_callback=lambda e: None
        )
    
    def on_restaurant_loaded(self, response):
        """Callback après chargement du restaurant"""
        items = response.get('items', [])
        if items:
            self.restaurant_id = items[0].get('id')
            self.load_menu()
    
    def load_menu(self):
        """Charge le menu"""
        if not self.restaurant_id:
            return
        
        self.show_loading()
        
        app = App.get_running_app()
        app.api_client.get(
            f'/api/menu/restaurants/{self.restaurant_id}/menu',
            success_callback=self.on_menu_loaded,
            error_callback=self.on_load_error
        )
    
    def on_menu_loaded(self, response):
        """Callback après chargement du menu"""
        items = response.get('items', [])
        self.menu_items = [MenuItem.from_dict(item) for item in items]
        self.filter_menu(self.current_filter)
    
    def on_load_error(self, error):
        """Callback en cas d'erreur"""
        self.show_error(f"Erreur: {error}")
    
    def show_loading(self):
        """Affiche le spinner"""
        container = self.ids.content_container
        container.clear_widgets()
        
        spinner = LoadingSpinner(message='Chargement du menu...')
        container.add_widget(spinner)
    
    def show_menu(self):
        """Affiche le menu"""
        container = self.ids.content_container
        container.clear_widgets()
        
        if not self.filtered_items:
            empty = EmptyState(
                icon='🍽️',
                title='Menu vide',
                message='Ajoutez des plats à votre menu'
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
        
        for item in self.filtered_items:
            card = self.create_menu_item_card(item)
            list_layout.add_widget(card)
        
        scroll.add_widget(list_layout)
        container.add_widget(scroll)
    
    def create_menu_item_card(self, item):
        """Crée une carte de menu avec actions"""
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        
        card = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=120,
            padding=10,
            spacing=10
        )
        
        card.canvas.before.clear()
        from kivy.graphics import Color, RoundedRectangle, Line
        with card.canvas.before:
            Color(1, 1, 1, 1)
            RoundedRectangle(pos=card.pos, size=card.size, radius=[10])
            Color(0.9, 0.9, 0.9, 1)
            Line(
                rounded_rectangle=(card.x, card.y, card.width, card.height, 10),
                width=1
            )
        
        # Informations
        info_box = BoxLayout(
            orientation='vertical',
            spacing=3,
            size_hint_x=0.6
        )
        
        info_box.add_widget(Label(
            text=item.name,
            font_size=16,
            bold=True,
            color=(0, 0, 0, 1),
            halign='left',
            valign='top',
            text_size=(None, None)
        ))
        
        info_box.add_widget(Label(
            text=item.description or '',
            font_size=12,
            color=(0.3, 0.3, 0.3, 1),
            halign='left',
            valign='top',
            text_size=(None, None)
        ))
        
        info_box.add_widget(Label(
            text=item.formatted_price,
            font_size=14,
            bold=True,
            color=(0.2, 0.6, 1, 1),
            halign='left',
            valign='bottom',
            text_size=(None, None)
        ))
        
        card.add_widget(info_box)
        
        # Actions
        actions_box = BoxLayout(
            orientation='vertical',
            spacing=5,
            size_hint_x=0.4
        )
        
        # Bouton toggle disponibilité
        btn_toggle = Button(
            text='Disponible' if item.is_available else 'Indisponible',
            size_hint_y=0.33,
            background_normal='',
            background_color=(0.2, 0.8, 0.2, 1) if item.is_available else (0.8, 0.3, 0.3, 1),
            font_size=12
        )
        btn_toggle.bind(on_press=lambda x: self.toggle_availability(item))
        actions_box.add_widget(btn_toggle)
        
        # Bouton modifier
        btn_edit = Button(
            text='Modifier',
            size_hint_y=0.33,
            background_normal='',
            background_color=(0.2, 0.6, 1, 1),
            font_size=12
        )
        btn_edit.bind(on_press=lambda x: self.show_edit_item_dialog(item))
        actions_box.add_widget(btn_edit)
        
        # Bouton supprimer
        btn_delete = Button(
            text='Supprimer',
            size_hint_y=0.34,
            background_normal='',
            background_color=(1, 0.3, 0.3, 1),
            font_size=12
        )
        btn_delete.bind(on_press=lambda x: self.confirm_delete_item(item))
        actions_box.add_widget(btn_delete)
        
        card.add_widget(actions_box)
        
        return card
    
    def show_error(self, message):
        """Affiche une erreur"""
        container = self.ids.content_container
        container.clear_widgets()
        
        empty = EmptyState(
            icon='⚠️',
            title='Erreur',
            message=message
        )
        container.add_widget(empty)
    
    def filter_menu(self, category):
        """Filtre le menu par catégorie"""
        self.current_filter = category
        
        # Mettre à jour les boutons
        buttons = {
            'all': 'btn_all',
            'Pizza': 'btn_pizza',
            'Entrée': 'btn_entree',
            'Dessert': 'btn_dessert',
            'Boisson': 'btn_boisson'
        }
        
        for key, btn_id in buttons.items():
            if hasattr(self.ids, btn_id):
                btn = getattr(self.ids, btn_id)
                if key == category:
                    btn.background_color = (0.2, 0.6, 1, 1)
                    btn.color = (1, 1, 1, 1)
                else:
                    btn.background_color = (0.9, 0.9, 0.9, 1)
                    btn.color = (0, 0, 0, 1)
        
        # Filtrer
        if category == 'all':
            self.filtered_items = self.menu_items.copy()
        else:
            self.filtered_items = [
                item for item in self.menu_items
                if item.category and category.lower() in item.category.lower()
            ]
        
        self.show_menu()
    
    def toggle_availability(self, item):
        """Toggle la disponibilité d'un item"""
        app = App.get_running_app()
        
        app.api_client.patch(
            f'/api/menu/menu/{item.id}/toggle-availability',
            success_callback=lambda r: self.on_item_toggled(item),
            error_callback=lambda e: None
        )
    
    def on_item_toggled(self, item):
        """Callback après toggle"""
        # Recharger le menu
        self.load_menu()
    
    def show_add_item_dialog(self):
        """Affiche le dialogue d'ajout d'item"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.textinput import TextInput
        from kivy.uix.button import Button
        from kivy.uix.spinner import Spinner
        
        content = BoxLayout(orientation='vertical', spacing=10, padding=10)
        
        # Nom
        content.add_widget(Label(text='Nom *', size_hint_y=None, height=25, halign='left'))
        name_input = TextInput(
            hint_text='Nom du plat',
            multiline=False,
            size_hint_y=None,
            height=40
        )
        content.add_widget(name_input)
        
        # Description
        content.add_widget(Label(text='Description', size_hint_y=None, height=25))
        desc_input = TextInput(
            hint_text='Description',
            multiline=True,
            size_hint_y=None,
            height=60
        )
        content.add_widget(desc_input)
        
        # Prix
        content.add_widget(Label(text='Prix (€) *', size_hint_y=None, height=25))
        price_input = TextInput(
            hint_text='0.00',
            multiline=False,
            input_type='number',
            size_hint_y=None,
            height=40
        )
        content.add_widget(price_input)
        
        # Catégorie
        content.add_widget(Label(text='Catégorie *', size_hint_y=None, height=25))
        category_spinner = Spinner(
            text='Pizza',
            values=['Pizza', 'Entrée', 'Dessert', 'Boisson', 'Autre'],
            size_hint_y=None,
            height=40
        )
        content.add_widget(category_spinner)
        
        # Temps de préparation
        content.add_widget(Label(text='Temps préparation (min)', size_hint_y=None, height=25))
        prep_input = TextInput(
            hint_text='15',
            multiline=False,
            input_type='number',
            size_hint_y=None,
            height=40
        )
        content.add_widget(prep_input)
        
        # Boutons
        buttons = BoxLayout(size_hint_y=None, height=50, spacing=10)
        
        btn_cancel = Button(text='Annuler')
        btn_ok = Button(
            text='Ajouter',
            background_color=(0.2, 0.8, 0.2, 1)
        )
        
        buttons.add_widget(btn_cancel)
        buttons.add_widget(btn_ok)
        content.add_widget(buttons)
        
        popup = Popup(
            title='Ajouter un plat',
            content=content,
            size_hint=(0.9, 0.8)
        )
        
        btn_cancel.bind(on_press=popup.dismiss)
        btn_ok.bind(on_press=lambda x: self.add_item(
            popup,
            name_input.text,
            desc_input.text,
            price_input.text,
            category_spinner.text,
            prep_input.text
        ))
        
        popup.open()
    
    def add_item(self, popup, name, description, price, category, prep_time):
        """Ajoute un item au menu"""
        # Validation
        if not name:
            return
        
        try:
            price_float = float(price) if price else 0
        except:
            return
        
        try:
            prep_int = int(prep_time) if prep_time else 15
        except:
            prep_int = 15
        
        # Préparer les données
        item_data = {
            'name': name,
            'description': description if description else None,
            'price': price_float,
            'category': category,
            'preparation_time': prep_int,
            'is_available': True
        }
        
        app = App.get_running_app()
        app.api_client.post(
            f'/api/menu/restaurants/{self.restaurant_id}/menu',
            data=item_data,
            success_callback=lambda r: self.on_item_added(popup),
            error_callback=lambda e: None
        )
    
    def on_item_added(self, popup):
        """Callback après ajout"""
        popup.dismiss()
        self.load_menu()
    
    def show_edit_item_dialog(self, item):
        """Affiche le dialogue de modification"""
        from kivy.uix.popup import Popup
        from kivy.uix.label import Label
        
        # Fonctionnalité à implémenter (similaire à add_item_dialog)
        popup = Popup(
            title='Modifier',
            content=Label(text='Fonctionnalité à venir'),
            size_hint=(0.8, 0.3)
        )
        popup.open()
    
    def confirm_delete_item(self, item):
        """Demande confirmation pour supprimer"""
        from kivy.uix.popup import Popup
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        from kivy.uix.button import Button
        
        content = BoxLayout(orientation='vertical', spacing=10, padding=10)
        content.add_widget(Label(
            text=f'Supprimer "{item.name}" ?',
            halign='center'
        ))
        
        buttons = BoxLayout(spacing=10, size_hint_y=None, height=50)
        
        btn_cancel = Button(text='Annuler')
        btn_ok = Button(
            text='Supprimer',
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
        btn_ok.bind(on_press=lambda x: self.delete_item(popup, item))
        
        popup.open()
    
    def delete_item(self, popup, item):
        """Supprime un item"""
        app = App.get_running_app()
        
        app.api_client.delete(
            f'/api/menu/menu/{item.id}',
            success_callback=lambda r: self.on_item_deleted(popup),
            error_callback=lambda e: None
        )
    
    def on_item_deleted(self, popup):
        """Callback après suppression"""
        popup.dismiss()
        self.load_menu()
    
    def go_back(self):
        """Retourne au dashboard"""
        self.manager.current = 'restaurant_dashboard'