"""
Service de paiement (simulation)
"""
from typing import Optional
from sqlalchemy.orm import Session

from app.models.order import Order, PaymentStatus, PaymentMethod


class PaymentService:
    """Service pour la gestion des paiements"""
    
    @staticmethod
    def process_payment(
        db: Session,
        order: Order,
        payment_method: PaymentMethod
    ) -> tuple[bool, str]:
        """
        Traite un paiement (SIMULATION)
        
        Args:
            db: Session de base de données
            order: Commande à payer
            payment_method: Méthode de paiement
            
        Returns:
            Tuple (success, message)
        """
        # SIMULATION : Toujours réussir pour le développement
        # Dans une vraie app, on intégrerait Stripe, PayPal, etc.
        
        if payment_method == PaymentMethod.CASH:
            # Cash : paiement à la livraison
            order.payment_status = PaymentStatus.PENDING
            message = "Payment will be collected on delivery"
            success = True
        
        elif payment_method == PaymentMethod.CARD:
            # Carte : simuler le paiement immédiat
            order.payment_status = PaymentStatus.PAID
            message = "Payment processed successfully"
            success = True
        
        elif payment_method == PaymentMethod.MOBILE_MONEY:
            # Mobile money : simuler le paiement immédiat
            order.payment_status = PaymentStatus.PAID
            message = "Mobile money payment processed successfully"
            success = True
        
        else:
            order.payment_status = PaymentStatus.FAILED
            message = "Unknown payment method"
            success = False
        
        db.commit()
        
        return success, message
    
    @staticmethod
    def refund_payment(
        db: Session,
        order: Order
    ) -> tuple[bool, str]:
        """
        Rembourse un paiement (SIMULATION)
        
        Args:
            db: Session de base de données
            order: Commande à rembourser
            
        Returns:
            Tuple (success, message)
        """
        if order.payment_status != PaymentStatus.PAID:
            return False, "Order has not been paid"
        
        # SIMULATION : Toujours réussir
        order.payment_status = PaymentStatus.REFUNDED
        db.commit()
        
        return True, f"Refund of {order.total_price} processed successfully"
    
    @staticmethod
    def get_payment_status(order: Order) -> str:
        """
        Récupère le statut de paiement d'une commande
        
        Args:
            order: Commande
            
        Returns:
            Statut de paiement
        """
        return order.payment_status.value