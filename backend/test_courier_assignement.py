"""
Script de test pour l'attribution de livreur
"""
from app.database import SessionLocal
from app.services.courier_assignment import assign_courier_to_order
from app.models.order import Order
from app.models.courier import Courier
from app.models.restaurant import Restaurant

def test_assignment():
    db = SessionLocal()
    
    try:
        # Vérifier les livreurs disponibles
        couriers = db.query(Courier).filter(
            Courier.is_available == True,
            Courier.is_active == True
        ).all()
        
        print(f"\n✅ Livreurs disponibles: {len(couriers)}")
        for c in couriers:
            print(f"  - Livreur {c.id}: GPS={c.current_latitude},{c.current_longitude} | Max={c.max_delivery_distance}km")
        
        # Vérifier la commande
        order_id = 4  # Changez selon votre commande
        order = db.query(Order).filter(Order.id == order_id).first()
        
        if order:
            print(f"\n✅ Commande {order_id}:")
            print(f"  - Restaurant: {order.restaurant_id}")
            print(f"  - Distance: {order.delivery_distance_km} km")
            print(f"  - Courier actuel: {order.courier_id}")
            
            # Vérifier le restaurant
            restaurant = db.query(Restaurant).filter(Restaurant.id == order.restaurant_id).first()
            if restaurant:
                print(f"\n✅ Restaurant {restaurant.id}:")
                print(f"  - Nom: {restaurant.name}")
                print(f"  - GPS: {restaurant.latitude},{restaurant.longitude}")
            
            # Tester l'attribution
            print(f"\n🚀 Test d'attribution...")
            success = assign_courier_to_order(order_id, db)
            
            if success:
                print(f"✅ Attribution réussie!")
            else:
                print(f"❌ Attribution échouée")
        else:
            print(f"❌ Commande {order_id} introuvable")
            
    finally:
        db.close()

if __name__ == "__main__":
    test_assignment()