"""
Routes pour la gestion des commandes avec calcul de distance
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from geopy.distance import geodesic
from geoalchemy2.functions import ST_GeogFromText
import random
import string
from app.services.courier_assignment import assign_courier_to_order, release_courier

from app.database import get_db
from app.schemas.order import (
    OrderCreate,
    OrderUpdate,
    OrderResponse,
    OrderStatusUpdate,
    OrderListResponse
)
from app.models.order import Order, OrderItem, OrderStatus, PaymentStatus
from app.models.restaurant import Restaurant
from app.models.menu import MenuItem
from app.models.user import User, UserRole
from app.api.deps import get_current_user, get_current_client
from app.config import settings

router = APIRouter()


def generate_order_number() -> str:
    """Génère un numéro de commande unique"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"ORD-{timestamp}-{random_suffix}"


def calculate_delivery_details(restaurant_lat: float, restaurant_lon: float, 
                               delivery_lat: float, delivery_lon: float) -> dict:
    """
    Calcule la distance et les frais de livraison avec geopy
    """
    # Calculer la distance avec geopy (en km)
    restaurant_coords = (restaurant_lat, restaurant_lon)
    delivery_coords = (delivery_lat, delivery_lon)
    
    distance_km = geodesic(restaurant_coords, delivery_coords).kilometers
    
    # Vérifier la distance maximale
    if distance_km > settings.MAX_DELIVERY_DISTANCE_KM:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Delivery distance ({distance_km:.2f} km) exceeds maximum ({settings.MAX_DELIVERY_DISTANCE_KM} km)"
        )
    
    # Calculer les frais de livraison : BASE_FEE + (distance * FEE_PER_KM)
    delivery_fee = settings.BASE_DELIVERY_FEE + (distance_km * settings.DELIVERY_FEE_PER_KM)
    delivery_fee = round(delivery_fee, 2)
    
    # Calculer le temps estimé de livraison : BASE_TIME + (distance * TIME_PER_KM)
    estimated_time = settings.BASE_DELIVERY_TIME_MINUTES + (distance_km * settings.TIME_PER_KM_MINUTES)
    estimated_time = int(round(estimated_time))
    
    return {
        "distance_km": round(distance_km, 2),
        "delivery_fee": delivery_fee,
        "estimated_delivery_time": estimated_time
    }


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_client)
):
    """
    Crée une nouvelle commande avec calcul automatique de distance
    """
    # 1. Vérifier que le restaurant existe et est ouvert
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == order_data.restaurant_id,
        Restaurant.deleted_at.is_(None)
    ).first()
    
    if not restaurant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Restaurant not found"
        )
    
    if not restaurant.is_open:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Restaurant is currently closed"
        )
    
    # 2. Calculer la distance et les frais de livraison
    try:
        delivery_details = calculate_delivery_details(
            restaurant.latitude,
            restaurant.longitude,
            order_data.delivery_latitude,
            order_data.delivery_longitude
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating delivery distance: {str(e)}"
        )
    
    # 3. Calculer le sous-total et vérifier les items
    subtotal = 0.0
    order_items_data = []
    
    for item_data in order_data.items:
        # Récupérer l'item du menu
        menu_item = db.query(MenuItem).filter(
            MenuItem.id == item_data.menu_item_id,
            MenuItem.restaurant_id == order_data.restaurant_id,
            MenuItem.deleted_at.is_(None)
        ).first()
        
        if not menu_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Menu item {item_data.menu_item_id} not found"
            )
        
        if not menu_item.is_available:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Menu item '{menu_item.name}' is currently unavailable"
            )
        
        # Calculer le sous-total de l'item
        item_subtotal = menu_item.price * item_data.quantity
        subtotal += item_subtotal
        
        # Stocker les données pour créer les OrderItems plus tard
        order_items_data.append({
            "menu_item": menu_item,
            "quantity": item_data.quantity,
            "customizations": item_data.customizations,
            "special_instructions": item_data.special_instructions,
            "subtotal": item_subtotal
        })
    
    # 4. Vérifier le minimum de commande
    if subtotal < restaurant.minimum_order:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Order subtotal ({subtotal:.2f}) is below minimum ({restaurant.minimum_order:.2f})"
        )
    
    # 5. Calculer les taxes et le total
    tax = round(subtotal * settings.TAX_RATE, 2)
    total_price = round(subtotal + delivery_details["delivery_fee"] + tax - order_data.discount, 2)
    
    # 6. Créer la commande
    db_order = Order(
        order_number=generate_order_number(),
        customer_id=current_user.id,
        restaurant_id=order_data.restaurant_id,
        status=OrderStatus.PENDING,
        
        # Adresse de livraison
        delivery_address=order_data.delivery_address,
        delivery_city=order_data.delivery_city,
        delivery_postal_code=order_data.delivery_postal_code,
        delivery_latitude=order_data.delivery_latitude,
        delivery_longitude=order_data.delivery_longitude,
        delivery_location=ST_GeogFromText(
            f'POINT({order_data.delivery_longitude} {order_data.delivery_latitude})'
        ),
        
        # Distance et temps
        delivery_distance_km=delivery_details["distance_km"],
        estimated_delivery_time=delivery_details["estimated_delivery_time"],
        
        # Contact
        customer_phone=order_data.customer_phone,
        customer_notes=order_data.customer_notes,
        
        # Montants
        subtotal=subtotal,
        delivery_fee=delivery_details["delivery_fee"],
        tax=tax,
        discount=order_data.discount,
        total_price=total_price,
        
        # Paiement
        payment_method=order_data.payment_method,
        payment_status=PaymentStatus.PENDING
    )
    
    db.add(db_order)
    db.flush()  # Pour obtenir l'ID de la commande
    
    # 7. Créer les OrderItems
    for item_data in order_items_data:
        db_order_item = OrderItem(
            order_id=db_order.id,
            menu_item_id=item_data["menu_item"].id,
            name=item_data["menu_item"].name,
            price=item_data["menu_item"].price,
            quantity=item_data["quantity"],
            customizations=item_data["customizations"],
            special_instructions=item_data["special_instructions"],
            subtotal=item_data["subtotal"]
        )
        db.add(db_order_item)
        
        # Incrémenter le compteur de commandes de l'item
        item_data["menu_item"].order_count += item_data["quantity"]
    
    db.commit()
    db.refresh(db_order)
    
    return db_order


@router.get("/", response_model=OrderListResponse)
def get_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),  # ✅ CORRECTION 1: le=100 → le=1000
    status: Optional[OrderStatus] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)  # ✅ CORRECTION 2: Utiliser get_current_user au lieu de get_current_client
):
    """
    Récupère les commandes selon le rôle de l'utilisateur
    - CLIENT : Ses propres commandes
    - RESTAURANT : Commandes de son restaurant
    - COURIER : Commandes qui lui sont assignées
    - ADMIN : TOUTES les commandes
    """
    query = db.query(Order)
    
    # Filtrer selon le rôle
    if current_user.role == UserRole.CLIENT:
        query = query.filter(Order.customer_id == current_user.id)
    
    elif current_user.role == UserRole.RESTAURANT:
        # Récupérer le restaurant de l'utilisateur
        restaurant = db.query(Restaurant).filter(
            Restaurant.owner_id == current_user.id
        ).first()
        if restaurant:
            query = query.filter(Order.restaurant_id == restaurant.id)
        else:
            return {"total": 0, "skip": skip, "limit": limit, "items": []}
    
    elif current_user.role == UserRole.COURIER:
        # Récupérer les commandes assignées au courier
        from app.models.courier import Courier
        courier = db.query(Courier).filter(Courier.user_id == current_user.id).first()
        if courier:
            query = query.filter(Order.courier_id == courier.id)
        else:
            return {"total": 0, "skip": skip, "limit": limit, "items": []}
    
    # ✅ CORRECTION 3: Si ADMIN, pas de filtre (voit tout)
    elif current_user.role == UserRole.ADMIN:
        # Pas de filtre, l'admin voit toutes les commandes
        pass
    
    # Filtre de statut (optionnel)
    if status:
        query = query.filter(Order.status == status)
    
    # Ordonner par date de création décroissante
    query = query.order_by(Order.created_at.desc())
    
    # Compter le total
    total = query.count()
    
    # Récupérer les résultats
    orders = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": orders
    }


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Récupère une commande par son ID
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Vérifier les permissions
    if current_user.role == UserRole.CLIENT and order.customer_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    elif current_user.role == UserRole.RESTAURANT:
        restaurant = db.query(Restaurant).filter(
            Restaurant.owner_id == current_user.id
        ).first()
        if not restaurant or order.restaurant_id != restaurant.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    elif current_user.role == UserRole.COURIER:
        from app.models.courier import Courier
        courier = db.query(Courier).filter(Courier.user_id == current_user.id).first()
        if not courier or order.courier_id != courier.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    # ✅ CORRECTION 4: Admin peut voir toutes les commandes
    elif current_user.role == UserRole.ADMIN:
        pass  # Admin peut tout voir
    
    return order


@router.patch("/{order_id}/status", response_model=OrderResponse)
def update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Met à jour le statut d'une commande avec attribution automatique des livreurs
    """
    # ✅ CORRECTION 1: Gestion d'erreur globale
    try:
        order = db.query(Order).filter(Order.id == order_id).first()
        
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found"
            )
        
        # Vérifier les permissions selon le nouveau statut
        new_status = status_update.status
        
        # Admin peut changer tous les statuts
        if current_user.role == UserRole.ADMIN:
            pass
        
        elif new_status in [OrderStatus.CONFIRMED, OrderStatus.PREPARING, OrderStatus.READY]:
            if current_user.role != UserRole.RESTAURANT:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only restaurant can update to this status"
                )
            restaurant = db.query(Restaurant).filter(
                Restaurant.owner_id == current_user.id
            ).first()
            if not restaurant or order.restaurant_id != restaurant.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Not enough permissions"
                )
        
        elif new_status in [OrderStatus.PICKED_UP, OrderStatus.DELIVERING, OrderStatus.DELIVERED]:
            if current_user.role != UserRole.COURIER:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Only courier can update to this status"
                )
            from app.models.courier import Courier
            courier = db.query(Courier).filter(Courier.user_id == current_user.id).first()
            if not courier or order.courier_id != courier.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Not enough permissions"
                )
        
        # Sauvegarder l'ancien statut pour rollback
        old_status = order.status
        
        # Mettre à jour le statut
        order.status = new_status
        
        # Mettre à jour les timestamps correspondants
        if new_status == OrderStatus.CONFIRMED:
            order.confirmed_at = datetime.utcnow()
        
        elif new_status == OrderStatus.PREPARING:
            pass
        
        elif new_status == OrderStatus.READY:
            order.prepared_at = datetime.utcnow()
            
            # ✅ CORRECTION 2: Attribution automatique avec gestion d'erreur
            print(f"🚀 Commande {order_id} prête - Recherche d'un livreur...")
            
            try:
                from app.services.courier_assignment import assign_courier_to_order
                
                assignment_success = assign_courier_to_order(order_id, db)
                
                if not assignment_success:
                    # Rollback du changement de statut
                    order.status = old_status
                    order.prepared_at = None
                    db.commit()
                    
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="No available courier found. Please ensure: 1) At least one courier is online, 2) Courier has GPS location set, 3) Delivery is within courier's range"
                    )
                
                print(f"✅ Livreur assigné à la commande {order_id}")
                
            except HTTPException:
                raise
            except ImportError as e:
                print(f"⚠️ Service d'attribution non disponible: {e}")
                # Continue sans attribution automatique
            except Exception as e:
                print(f"❌ Erreur lors de l'attribution: {str(e)}")
                import traceback
                traceback.print_exc()
                
                # Rollback
                order.status = old_status
                order.prepared_at = None
                db.commit()
                
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Error assigning courier: {str(e)}"
                )
        
        elif new_status == OrderStatus.PICKED_UP:
            order.picked_up_at = datetime.utcnow()
        
        elif new_status == OrderStatus.DELIVERING:
            pass
        
        elif new_status == OrderStatus.DELIVERED:
            order.delivered_at = datetime.utcnow()
            order.payment_status = PaymentStatus.PAID
            
            # Mettre à jour les stats du courier ET le libérer
            if order.courier_id:
                from app.models.courier import Courier
                courier = db.query(Courier).filter(Courier.id == order.courier_id).first()
                
                if courier:
                    # Stats
                    courier.successful_deliveries += 1
                    courier.total_deliveries += 1
                    courier.total_earnings += order.delivery_fee
                    
                    # Libérer le livreur
                    try:
                        from app.services.courier_assignment import release_courier
                        release_courier(order.courier_id, db)
                    except:
                        # Fallback manuel
                        courier.current_orders = max(0, (courier.current_orders or 0) - 1)
                        if courier.current_orders == 0:
                            courier.is_available = True
        
        elif new_status == OrderStatus.CANCELLED:
            order.cancelled_at = datetime.utcnow()
            
            # Mettre à jour les stats ET libérer le courier
            if order.courier_id:
                from app.models.courier import Courier
                courier = db.query(Courier).filter(Courier.id == order.courier_id).first()
                
                if courier:
                    # Stats
                    courier.cancelled_deliveries += 1
                    courier.total_deliveries += 1
                    
                    # Libérer le livreur
                    try:
                        from app.services.courier_assignment import release_courier
                        release_courier(order.courier_id, db)
                    except:
                        # Fallback manuel
                        courier.current_orders = max(0, (courier.current_orders or 0) - 1)
                        if courier.current_orders == 0:
                            courier.is_available = True
        
        db.commit()
        db.refresh(order)
        
        return order
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Erreur dans update_order_status: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)  # ✅ CORRECTION 6: Permettre à l'admin aussi
):
    """
    Annule une commande (seulement si PENDING ou CONFIRMED)
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # ✅ CORRECTION 7: Vérifier que c'est le client OU l'admin
    if current_user.role == UserRole.CLIENT:
        if order.customer_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    elif current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    # Vérifier que la commande peut être annulée
    if order.status not in [OrderStatus.PENDING, OrderStatus.CONFIRMED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel order with status {order.status.value}"
        )
    
    # Annuler la commande
    order.status = OrderStatus.CANCELLED
    order.cancelled_at = datetime.utcnow()
    
    db.commit()
    
    return None