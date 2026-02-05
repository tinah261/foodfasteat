"""
Service de notifications
"""
from kivy.logger import Logger
from plyer import notification


class NotificationService:
    """Service pour afficher des notifications"""
    
    def __init__(self):
        self.app_name = "Food Delivery"
    
    def show_notification(self, title, message, timeout=10):
        """Affiche une notification"""
        Logger.info(f"NotificationService: Showing notification: {title}")
        
        try:
            notification.notify(
                title=title,
                message=message,
                app_name=self.app_name,
                timeout=timeout
            )
        except Exception as e:
            Logger.error(f"NotificationService: Error showing notification: {e}")
    
    def show_order_update(self, order_number, status):
        """Notification de mise à jour de commande"""
        status_messages = {
            'confirmed': 'Votre commande a été confirmée !',
            'preparing': 'Votre commande est en préparation',
            'ready': 'Votre commande est prête pour la livraison',
            'picked_up': 'Le livreur a récupéré votre commande',
            'delivering': 'Votre commande est en cours de livraison',
            'delivered': 'Votre commande a été livrée. Bon appétit !'
        }
        
        message = status_messages.get(status, f'Commande {order_number} mise à jour')
        
        self.show_notification(
            title=f"Commande #{order_number}",
            message=message
        )
    
    def show_new_order(self, order_number):
        """Notification de nouvelle commande (restaurant)"""
        self.show_notification(
            title="Nouvelle commande !",
            message=f"Commande #{order_number} reçue"
        )
    
    def show_delivery_assigned(self, order_number):
        """Notification d'assignation de livraison (courier)"""
        self.show_notification(
            title="Nouvelle livraison",
            message=f"Livraison #{order_number} assignée"
        )