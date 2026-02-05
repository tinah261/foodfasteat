"""
Écran des revenus livreur
"""
from kivy.uix.screenmanager import Screen
from kivy.properties import NumericProperty, StringProperty, ListProperty
from kivy.lang import Builder
from kivy.app import App
from datetime import datetime, timedelta

Builder.load_string('''
<EarningsScreen>:
    name: 'earnings'
    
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
                text: 'Mes revenus'
                font_size: dp(20)
                bold: True
                color: 1, 1, 1, 1
                halign: 'center'
                size_hint_x: 0.7
            
            Button:
                text: '🔄'
                font_size: dp(24)
                size_hint_x: 0.15
                background_color: 0, 0, 0, 0
                color: 1, 1, 1, 1
                on_press: root.load_earnings()
        
        # Sélecteur de période
        BoxLayout:
            size_hint_y: None
            height: dp(50)
            padding: [dp(15), 0]
            spacing: dp(10)
            
            Button:
                id: btn_today
                text: "Aujourd'hui"
                background_normal: ''
                background_color: 0.2, 0.6, 1, 1
                on_press: root.change_period('today')
            
            Button:
                id: btn_week
                text: 'Cette semaine'
                background_normal: ''
                background_color: 0.9, 0.9, 0.9, 1
                color: 0, 0, 0, 1
                on_press: root.change_period('week')
            
            Button:
                id: btn_month
                text: 'Ce mois'
                background_normal: ''
                background_color: 0.9, 0.9, 0.9, 1
                color: 0, 0, 0, 1
                on_press: root.change_period('month')
        
        ScrollView:
            do_scroll_x: False
            
            BoxLayout:
                orientation: 'vertical'
                spacing: dp(15)
                padding: dp(15)
                size_hint_y: None
                height: self.minimum_height
                
                # Revenus totaux - Carte principale
                BoxLayout:
                    orientation: 'vertical'
                    spacing: dp(10)
                    padding: dp(20)
                    size_hint_y: None
                    height: dp(150)
                    
                    canvas.before:
                        Color:
                            rgba: 0.2, 0.8, 0.2, 0.15
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(15)]
                    
                    Label:
                        text: root.period_label
                        font_size: dp(14)
                        color: 0.5, 0.5, 0.5, 1
                        size_hint_y: None
                        height: dp(25)
                    
                    Label:
                        text: root.total_earnings
                        font_size: dp(48)
                        bold: True
                        color: 0.2, 0.8, 0.2, 1
                        size_hint_y: None
                        height: dp(60)
                    
                    Label:
                        text: 'Revenus totaux'
                        font_size: dp(16)
                        color: 0.3, 0.3, 0.3, 1
                        size_hint_y: None
                        height: dp(25)
                
                # Statistiques détaillées
                GridLayout:
                    cols: 2
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(280)
                    
                    # Livraisons complétées
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(15)
                        
                        canvas.before:
                            Color:
                                rgba: 0.2, 0.6, 1, 0.1
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(10)]
                        
                        Label:
                            text: 'Livraisons'
                            font_size: dp(13)
                            color: 0.5, 0.5, 0.5, 1
                            size_hint_y: 0.3
                        
                        Label:
                            text: str(root.completed_deliveries)
                            font_size: dp(36)
                            bold: True
                            color: 0.2, 0.6, 1, 1
                            size_hint_y: 0.7
                    
                    # Revenu moyen
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(15)
                        
                        canvas.before:
                            Color:
                                rgba: 1, 0.7, 0, 0.1
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(10)]
                        
                        Label:
                            text: 'Moy/livraison'
                            font_size: dp(13)
                            color: 0.5, 0.5, 0.5, 1
                            size_hint_y: 0.3
                        
                        Label:
                            text: root.average_per_delivery
                            font_size: dp(28)
                            bold: True
                            color: 1, 0.7, 0, 1
                            size_hint_y: 0.7
                    
                    # Distance totale
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(15)
                        
                        canvas.before:
                            Color:
                                rgba: 0.8, 0.3, 1, 0.1
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(10)]
                        
                        Label:
                            text: 'Distance'
                            font_size: dp(13)
                            color: 0.5, 0.5, 0.5, 1
                            size_hint_y: 0.3
                        
                        Label:
                            text: root.total_distance
                            font_size: dp(28)
                            bold: True
                            color: 0.8, 0.3, 1, 1
                            size_hint_y: 0.7
                    
                    # Temps total
                    BoxLayout:
                        orientation: 'vertical'
                        padding: dp(15)
                        
                        canvas.before:
                            Color:
                                rgba: 0.2, 0.8, 0.8, 0.1
                            RoundedRectangle:
                                pos: self.pos
                                size: self.size
                                radius: [dp(10)]
                        
                        Label:
                            text: 'Temps'
                            font_size: dp(13)
                            color: 0.5, 0.5, 0.5, 1
                            size_hint_y: 0.3
                        
                        Label:
                            text: root.total_time
                            font_size: dp(28)
                            bold: True
                            color: 0.2, 0.8, 0.8, 1
                            size_hint_y: 0.7
                
                # Performance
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
                        text: 'Performance'
                        font_size: dp(16)
                        bold: True
                        color: 0, 0, 0, 1
                        halign: 'left'
                        size_hint_y: None
                        height: dp(30)
                        text_size: self.size
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(30)
                        Label:
                            text: 'Taux de complétion'
                            color: 0.3, 0.3, 0.3, 1
                            halign: 'left'
                        Label:
                            text: f'{root.completion_rate}%'
                            bold: True
                            color: 0.2, 0.8, 0.2, 1
                            halign: 'right'
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(30)
                        Label:
                            text: 'Note moyenne'
                            color: 0.3, 0.3, 0.3, 1
                            halign: 'left'
                        Label:
                            text: f'{root.average_rating:.1f}/5.0 {root.rating_stars}'
                            bold: True
                            color: 1, 0.7, 0, 1
                            halign: 'right'
                    
                    BoxLayout:
                        size_hint_y: None
                        height: dp(30)
                        Label:
                            text: 'Livraisons annulées'
                            color: 0.3, 0.3, 0.3, 1
                            halign: 'left'
                        Label:
                            text: str(root.cancelled_deliveries)
                            color: 1, 0.3, 0.3, 1
                            halign: 'right'
                
                # Meilleures journées
                Label:
                    text: 'Meilleures journées'
                    font_size: dp(16)
                    bold: True
                    color: 0, 0, 0, 1
                    halign: 'left'
                    size_hint_y: None
                    height: dp(35)
                    text_size: self.size
                
                BoxLayout:
                    id: best_days_container
                    orientation: 'vertical'
                    spacing: dp(5)
                    size_hint_y: None
                    height: dp(150)
                
                # Info
                BoxLayout:
                    orientation: 'vertical'
                    padding: dp(20)
                    spacing: dp(10)
                    size_hint_y: None
                    height: dp(120)
                    
                    canvas.before:
                        Color:
                            rgba: 0.2, 0.6, 1, 0.1
                        RoundedRectangle:
                            pos: self.pos
                            size: self.size
                            radius: [dp(10)]
                    
                    Label:
                        text: 'ℹ️'
                        font_size: dp(30)
                        size_hint_y: None
                        height: dp(40)
                    
                    Label:
                        text: 'Les revenus sont calculés à 70% des frais de livraison'
                        font_size: dp(13)
                        color: 0.5, 0.5, 0.5, 1
                        halign: 'center'
                        text_size: self.size
                
                Widget:
                    size_hint_y: None
                    height: dp(20)
''')


class EarningsScreen(Screen):
    """Écran des revenus livreur"""
    
    period_label = StringProperty('Aujourd\'hui')
    total_earnings = StringProperty('0.00 €')
    completed_deliveries = NumericProperty(0)
    average_per_delivery = StringProperty('0.00 €')
    total_distance = StringProperty('0 km')
    total_time = StringProperty('0h')
    completion_rate = NumericProperty(0)
    average_rating = NumericProperty(0)
    rating_stars = StringProperty('☆☆☆☆☆')
    cancelled_deliveries = NumericProperty(0)
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.current_period = 'today'
        self.all_deliveries = []
    
    def on_enter(self):
        """Appelé quand l'écran est affiché"""
        self.load_earnings()
    
    def load_earnings(self):
        """Charge les données de revenus"""
        app = App.get_running_app()
        
        # Charger toutes les livraisons
        app.api_client.get(
            '/api/orders/',
            params={'limit': 1000},
            success_callback=self.on_earnings_loaded,
            error_callback=lambda e: None
        )
        
        # Charger les infos du courier (pour la note)
        app.api_client.get(
            '/api/couriers/me',
            success_callback=self.on_courier_loaded,
            error_callback=lambda e: None
        )
    
    def on_earnings_loaded(self, response):
        """Callback après chargement"""
        from models.order import Order
        
        all_orders = [Order.from_dict(o) for o in response.get('items', [])]
        
        # Filtrer par période
        self.all_deliveries = self.filter_by_period(all_orders, self.current_period)
        
        # Calculer les stats
        self.calculate_stats()
    
    def on_courier_loaded(self, response):
        """Callback après chargement du courier"""
        from models.courier import Courier
        
        courier = Courier.from_dict(response)
        self.average_rating = courier.average_rating
        
        # Calculer les étoiles
        full_stars = int(self.average_rating)
        half_star = 1 if (self.average_rating - full_stars) >= 0.5 else 0
        empty_stars = 5 - full_stars - half_star
        
        self.rating_stars = '★' * full_stars + '☆' * half_star + '☆' * empty_stars
    
    def filter_by_period(self, orders, period):
        """Filtre les commandes par période"""
        now = datetime.now()
        
        if period == 'today':
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == 'week':
            start = now - timedelta(days=now.weekday())
            start = start.replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == 'month':
            start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        else:
            return orders
        
        filtered = []
        for order in orders:
            if order.delivered_at:
                try:
                    delivered_date = datetime.fromisoformat(order.delivered_at.replace('Z', '+00:00'))
                    if delivered_date >= start:
                        filtered.append(order)
                except:
                    pass
        
        return filtered
    
    def calculate_stats(self):
        """Calcule les statistiques"""
        # Livraisons complétées
        completed = [o for o in self.all_deliveries if o.status == 'delivered']
        self.completed_deliveries = len(completed)
        
        # Revenus totaux (70% des delivery_fee)
        total = sum(o.delivery_fee * 0.7 for o in completed)
        self.total_earnings = f'{total:.2f} €'
        
        # Revenu moyen par livraison
        if self.completed_deliveries > 0:
            avg = total / self.completed_deliveries
            self.average_per_delivery = f'{avg:.2f} €'
        else:
            self.average_per_delivery = '0.00 €'
        
        # Distance totale
        total_km = sum(o.delivery_distance_km for o in completed)
        self.total_distance = f'{total_km:.1f} km'
        
        # Temps total (estimation: 30 min par livraison)
        total_minutes = self.completed_deliveries * 30
        hours = total_minutes // 60
        minutes = total_minutes % 60
        self.total_time = f'{hours}h{minutes:02d}' if hours > 0 else f'{minutes}min'
        
        # Taux de complétion
        total_assigned = len(self.all_deliveries)
        if total_assigned > 0:
            self.completion_rate = int((self.completed_deliveries / total_assigned) * 100)
        else:
            self.completion_rate = 100
        
        # Annulées
        self.cancelled_deliveries = sum(1 for o in self.all_deliveries if o.status == 'cancelled')
        
        # Meilleures journées
        self.show_best_days(completed)
    
    def show_best_days(self, completed_orders):
        """Affiche les meilleures journées"""
        container = self.ids.best_days_container
        container.clear_widgets()
        
        if not completed_orders:
            from kivy.uix.label import Label
            container.add_widget(Label(
                text='Aucune donnée disponible',
                color=(0.5, 0.5, 0.5, 1)
            ))
            return
        
        # Grouper par jour
        from collections import defaultdict
        
        daily_earnings = defaultdict(float)
        
        for order in completed_orders:
            if order.delivered_at:
                try:
                    date = datetime.fromisoformat(order.delivered_at.replace('Z', '+00:00'))
                    day_key = date.strftime('%Y-%m-%d')
                    daily_earnings[day_key] += order.delivery_fee * 0.7
                except:
                    pass
        
        # Trier et prendre le top 3
        sorted_days = sorted(daily_earnings.items(), key=lambda x: x[1], reverse=True)[:3]
        
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.label import Label
        
        for i, (day, earnings) in enumerate(sorted_days, 1):
            day_box = BoxLayout(
                size_hint_y=None,
                height=40,
                spacing=10
            )
            
            # Rang
            day_box.add_widget(Label(
                text=f'#{i}',
                font_size=16,
                bold=True,
                color=(0.2, 0.6, 1, 1),
                size_hint_x=0.15
            ))
            
            # Date
            try:
                date_obj = datetime.strptime(day, '%Y-%m-%d')
                date_text = date_obj.strftime('%d/%m/%Y')
            except:
                date_text = day
            
            day_box.add_widget(Label(
                text=date_text,
                font_size=14,
                color=(0, 0, 0, 1),
                halign='left',
                size_hint_x=0.55
            ))
            
            # Revenus
            day_box.add_widget(Label(
                text=f'{earnings:.2f} €',
                font_size=14,
                bold=True,
                color=(0.2, 0.8, 0.2, 1),
                halign='right',
                size_hint_x=0.3
            ))
            
            container.add_widget(day_box)
    
    def change_period(self, period):
        """Change la période"""
        self.current_period = period
        
        # Mettre à jour les labels
        labels = {
            'today': "Aujourd'hui",
            'week': 'Cette semaine',
            'month': 'Ce mois'
        }
        self.period_label = labels.get(period, 'Aujourd\'hui')
        
        # Mettre à jour les boutons
        buttons = {
            'today': self.ids.btn_today,
            'week': self.ids.btn_week,
            'month': self.ids.btn_month
        }
        
        for key, btn in buttons.items():
            if key == period:
                btn.background_color = (0.2, 0.6, 1, 1)
                btn.color = (1, 1, 1, 1)
            else:
                btn.background_color = (0.9, 0.9, 0.9, 1)
                btn.color = (0, 0, 0, 1)
        
        # Recharger les données
        self.load_earnings()
    
    def go_back(self):
        """Retourne au dashboard"""
        self.manager.current = 'courier_dashboard'