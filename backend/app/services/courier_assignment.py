"""
Service d'attribution automatique des livreurs
"""
from sqlalchemy.orm import Session
from typing import Optional
from geopy.distance import geodesic
from datetime import datetime

from app.models.order import Order, OrderStatus
from app.models.courier import Courier
from app.models.restaurant import Restaurant


def find_best_courier(
    order: Order,
    restaurant: Restaurant,
    db: Session
) -> Optional[Courier]:
    """
    Trouve le meilleur livreur disponible pour une commande
    """
    try:
        # Récupérer tous les livreurs disponibles
        available_couriers = db.query(Courier).filter(
            Courier.is_available == True,
            Courier.is_active == True,
            Courier.deleted_at.is_(None)
        ).all()
        
        if not available_couriers:
            print("❌ Aucun livreur disponible dans la base")
            return None
        
        print(f"✅ {len(available_couriers)} livreur(s) disponible(s)")
        
        # Calculer la distance pour chaque livreur
        courier_distances = []
        
        for courier in available_couriers:
            # ✅ CORRECTION 1: Vérifier que les coordonnées existent
            if courier.current_latitude is None or courier.current_longitude is None:
                print(f"⚠️ Livreur {courier.id} sans position GPS - ignoré")
                continue
            
            # Distance entre le livreur et le restaurant
            courier_coords = (courier.current_latitude, courier.current_longitude)
            restaurant_coords = (restaurant.latitude, restaurant.longitude)
            
            distance_to_restaurant = geodesic(courier_coords, restaurant_coords).kilometers
            
            # ✅ CORRECTION 2: Vérifier delivery_distance_km
            if not hasattr(order, 'delivery_distance_km') or order.delivery_distance_km is None:
                print(f"⚠️ Commande {order.id} sans delivery_distance_km")
                total_distance = distance_to_restaurant
            else:
                total_distance = distance_to_restaurant + order.delivery_distance_km
            
            # Vérifier que la distance totale est dans la limite du livreur
            if total_distance <= courier.max_delivery_distance:
                courier_distances.append({
                    'courier': courier,
                    'distance': distance_to_restaurant
                })
                print(f"✅ Livreur {courier.id} compatible (distance: {distance_to_restaurant:.2f} km)")
            else:
                print(f"⚠️ Livreur {courier.id} trop loin ({total_distance:.2f} km > {courier.max_delivery_distance} km)")
        
        if not courier_distances:
            print("❌ Aucun livreur dans la zone de livraison")
            return None
        
        # Trier par distance (le plus proche en premier)
        courier_distances.sort(key=lambda x: x['distance'])
        
        best_courier = courier_distances[0]['courier']
        print(f"✅ Meilleur livreur: {best_courier.id} (distance: {courier_distances[0]['distance']:.2f} km)")
        
        return best_courier
        
    except Exception as e:
        print(f"❌ Erreur dans find_best_courier: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def assign_courier_to_order(
    order_id: int,
    db: Session
) -> bool:
    """
    Assigne automatiquement un livreur à une commande
    """
    try:
        print(f"🚀 Début attribution livreur pour commande {order_id}")
        
        # ✅ CORRECTION 3: Récupérer la commande
        order = db.query(Order).filter(Order.id == order_id).first()
        
        if not order:
            print(f"❌ Commande {order_id} introuvable")
            return False
        
        # Vérifier que la commande n'a pas déjà un livreur
        if order.courier_id:
            print(f"⚠️ Commande {order_id} a déjà un livreur ({order.courier_id})")
            return True
        
        # ✅ CORRECTION 4: Récupérer le restaurant
        restaurant = db.query(Restaurant).filter(
            Restaurant.id == order.restaurant_id,
            Restaurant.deleted_at.is_(None)
        ).first()
        
        if not restaurant:
            print(f"❌ Restaurant {order.restaurant_id} introuvable")
            return False
        
        print(f"✅ Restaurant trouvé: {restaurant.name}")
        
        # ✅ CORRECTION 5: Vérifier coordonnées restaurant
        if restaurant.latitude is None or restaurant.longitude is None:
            print(f"❌ Restaurant {restaurant.id} sans coordonnées GPS")
            return False
        
        # Trouver le meilleur livreur
        courier = find_best_courier(order, restaurant, db)
        
        if not courier:
            print(f"❌ Aucun livreur disponible pour commande {order_id}")
            return False
        
        # ✅ CORRECTION 6: Assigner le livreur
        order.courier_id = courier.id
        order.assigned_at = datetime.utcnow()
        
        # Mettre le livreur comme occupé
        courier.is_available = False
        courier.current_orders = (courier.current_orders or 0) + 1
        
        db.commit()
        
        print(f"✅ Livreur {courier.id} assigné à commande {order_id}")
        return True
        
    except Exception as e:
        print(f"❌ Erreur dans assign_courier_to_order: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False


def release_courier(
    courier_id: int,
    db: Session
):
    """
    Libère un livreur après une livraison
    """
    try:
        courier = db.query(Courier).filter(Courier.id == courier_id).first()
        
        if courier:
            courier.current_orders = max(0, (courier.current_orders or 0) - 1)
            
            # Remettre disponible si pas d'autres commandes
            if courier.current_orders == 0:
                courier.is_available = True
            
            db.commit()
            print(f"✅ Livreur {courier_id} libéré (commandes restantes: {courier.current_orders})")
        else:
            print(f"⚠️ Livreur {courier_id} introuvable")
            
    except Exception as e:
        print(f"❌ Erreur dans release_courier: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()