"""
Service de notifications
"""
from typing import Optional, List
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.user import User
from app.models.order import Order


class NotificationService:
    """Service pour l'envoi de notifications"""
    
    @staticmethod
    def send_order_notification(
        user: User,
        order: Order,
        notification_type: str,
        message: str
    ) -> bool:
        """
        Envoie une notification concernant une commande
        
        Args:
            user: Utilisateur destinataire
            order: Commande concernée
            notification_type: Type de notification
            message: Message à envoyer
            
        Returns:
            True si envoi réussi
        """
        # SIMULATION : Juste logger
        # Dans une vraie app, on enverrait via:
        # - Email (SMTP)
        # - SMS (Twilio)
        # - Push notification (Firebase)
        # - WebSocket (temps réel)
        
        print(f"""
        📧 NOTIFICATION
        To: {user.email} ({user.full_name})
        Type: {notification_type}
        Order: {order.order_number}
        Message: {message}
        Time: {datetime.utcnow()}
        """)
        
        return True
    
    @staticmethod
    def notify_order_confirmed(db: Session, order: Order):
        """Notifie que la commande est confirmée"""
        customer = db.query(User).filter(User.id == order.customer_id).first()
        
        if customer:
            NotificationService.send_order_notification(
                customer,
                order,
                "ORDER_CONFIRMED",
                f"Votre commande {order.order_number} a été confirmée par le restaurant."
            )
    
    @staticmethod
    def notify_order_ready(db: Session, order: Order):
        """Notifie que la commande est prête"""
        customer = db.query(User).filter(User.id == order.customer_id).first()
        
        if customer:
            NotificationService.send_order_notification(
                customer,
                order,
                "ORDER_READY",
                f"Votre commande {order.order_number} est prête pour la livraison."
            )
    
    @staticmethod
    def notify_order_picked_up(db: Session, order: Order):
        """Notifie que la commande a été récupérée"""
        customer = db.query(User).filter(User.id == order.customer_id).first()
        
        if customer:
            NotificationService.send_order_notification(
                customer,
                order,
                "ORDER_PICKED_UP",
                f"Votre commande {order.order_number} a été récupérée par le livreur."
            )
    
    @staticmethod
    def notify_order_delivering(db: Session, order: Order):
        """Notifie que la commande est en cours de livraison"""
        customer = db.query(User).filter(User.id == order.customer_id).first()
        
        if customer:
            NotificationService.send_order_notification(
                customer,
                order,
                "ORDER_DELIVERING",
                f"Votre commande {order.order_number} est en cours de livraison."
            )
    
    @staticmethod
    def notify_order_delivered(db: Session, order: Order):
        """Notifie que la commande a été livrée"""
        customer = db.query(User).filter(User.id == order.customer_id).first()
        
        if customer:
            NotificationService.send_order_notification(
                customer,
                order,
                "ORDER_DELIVERED",
                f"Votre commande {order.order_number} a été livrée. Bon appétit !"
            )
    
    @staticmethod
    def notify_new_order_to_restaurant(db: Session, order: Order):
        """Notifie le restaurant d'une nouvelle commande"""
        from app.models.restaurant import Restaurant
        
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == order.restaurant_id
        ).first()
        
        if restaurant and restaurant.owner:
            NotificationService.send_order_notification(
                restaurant.owner,
                order,
                "NEW_ORDER",
                f"Nouvelle commande {order.order_number} reçue !"
            )
    
    @staticmethod
    def notify_courier_assignment(db: Session, order: Order):
        """Notifie le livreur d'une assignation"""
        from app.models.courier import Courier
        
        if order.courier_id:
            courier = db.query(Courier).filter(Courier.id == order.courier_id).first()
            if courier and courier.user:
                NotificationService.send_order_notification(
                    courier.user,
                    order,
                    "COURIER_ASSIGNMENT",
                    f"Vous avez été assigné à la commande {order.order_number}."
                )