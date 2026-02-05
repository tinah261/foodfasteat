"""
Script pour peupler la base de données avec des données de test
"""
import sys
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, check_db_connection
from app.models.user import User, UserRole
from app.models.user import User
from app.models.courier import Courier, VehicleType, CourierStatus
from app.models.restaurant import Restaurant
from app.models.menu import MenuItem
from app.core.security import get_password_hash


def seed_database() -> bool:
    """
    Peuple la base de données avec des données de test
    
    Returns:
        True si succès, False sinon
    """
    db: Session = SessionLocal()
    
    try:
        print("\n🌱 Seeding database with test data...")
        print("=" * 60)
        
        # ========== 1. CLIENTS ==========
        print("👥 Création des clients...")
        customers_data = [
            {
                "email": "client1@test.com",
                "username": "client1",
                "first_name": "Jean",
                "last_name": "Dupont",
                "phone": "+261340000001",
                "address": "Lot II M 45 Ambatoroka, Antananarivo",
                "city": "Antananarivo",
                "postal_code": "101"
            },
            {
                "email": "client2@test.com",
                "username": "client2",
                "first_name": "Marie",
                "last_name": "Martin",
                "phone": "+261340000002",
                "address": "12 Avenue de l'Indépendance, Antananarivo",
                "city": "Antananarivo",
                "postal_code": "101"
            },
            {
                "email": "client3@test.com",
                "username": "client3",
                "first_name": "Pierre",
                "last_name": "Bernard",
                "phone": "+261340000003",
                "address": "Lot VK 23 Ankorondrano, Antananarivo",
                "city": "Antananarivo",
                "postal_code": "101"
            }
        ]
        
        customers = []
        for data in customers_data:
            user = User(
                email=data["email"],
                username=data["username"],
                hashed_password=get_password_hash("password123"),
                full_name=f"{data['first_name']} {data['last_name']}",
                role=UserRole.CLIENT,  # ✅ Changé pour correspondre aux tests Postman
                is_active=True,
                is_verified=True,
                phone=data["phone"]
            )
            db.add(user)
            db.flush()
            
            user = User(
                id=user.id,
                delivery_address=data["address"],
                delivery_city=data["city"],
                delivery_postal_code=data["postal_code"],
                delivery_latitude=-18.8792 + (len(customers) * 0.01),
                delivery_longitude=47.5079 + (len(customers) * 0.01)
            )
            db.add(user)
            customers.append(user)
        
        print(f"   ✅ {len(customers)} clients créés")
        
        # ========== 2. LIVREURS ==========
        print("\n🏍️  Création des livreurs...")
        couriers_data = [
            {
                "email": "livreur1@test.com",
                "username": "livreur1",
                "first_name": "Rakoto",
                "last_name": "Jean",
                "phone": "+261340000011",
                "vehicle": VehicleType.MOTORCYCLE,
                "lat": -18.8792,
                "lng": 47.5079
            },
            {
                "email": "livreur2@test.com",
                "username": "livreur2",
                "first_name": "Rabe",
                "last_name": "Pierre",
                "phone": "+261340000012",
                "vehicle": VehicleType.SCOOTER,
                "lat": -18.8892,
                "lng": 47.5179
            },
            {
                "email": "livreur3@test.com",
                "username": "livreur3",
                "first_name": "Andry",
                "last_name": "Luc",
                "phone": "+261340000013",
                "vehicle": VehicleType.BICYCLE,
                "lat": -18.8692,
                "lng": 47.4979
            }
        ]
        
        couriers = []
        for data in couriers_data:
            user = User(
                email=data["email"],
                username=data["username"],
                hashed_password=get_password_hash("password123"),  # ✅ Correct: hashed_password
                full_name=f"{data['first_name']} {data['last_name']}",
                role=UserRole.COURIER,
                is_active=True,
                is_verified=True,
                phone=data["phone"]
            )
            db.add(user)
            db.flush()
            
            courier = Courier(
                user_id=user.id,
                first_name=data["first_name"],
                last_name=data["last_name"],
                vehicle_type=data["vehicle"],
                status=CourierStatus.AVAILABLE,
                is_available=True,
                is_active=True,
                current_latitude=data["lat"],
                current_longitude=data["lng"],
                max_delivery_distance=10.0,
                current_orders=0  # ✅ Initialisation à 0
            )
            db.add(courier)
            couriers.append(courier)
        
        print(f"   ✅ {len(couriers)} livreurs créés")
        
        # ========== 3. PROPRIÉTAIRES DE RESTAURANTS ==========
        print("\n🏪 Création des propriétaires de restaurants...")
        owners_data = [
            {
                "email": "owner1@test.com",
                "username": "owner1",
                "first_name": "Hery",
                "last_name": "Rasolofo",
                "phone": "+261340000021"
            },
            {
                "email": "owner2@test.com",
                "username": "owner2",
                "first_name": "Nivo",
                "last_name": "Rakoto",
                "phone": "+261340000022"
            }
        ]
        
        owners = []
        for data in owners_data:
            user = User(
                email=data["email"],
                username=data["username"],
                hashed_password=get_password_hash("password123"),
                full_name=f"{data['first_name']} {data['last_name']}",
                role=UserRole.RESTAURANT,  # ✅ Changé pour correspondre aux tests Postman
                is_active=True,
                is_verified=True,
                phone=data["phone"]
            )
            db.add(user)
            db.flush()
            
            owner = RestaurantOwner(
                user_id=user.id,
                first_name=data["first_name"],
                last_name=data["last_name"],
                phone_number=data["phone"]
            )
            db.add(owner)
            owners.append(owner)
        
        print(f"   ✅ {len(owners)} propriétaires créés")
        
        # ========== 4. RESTAURANTS ==========
        print("\n🍽️  Création des restaurants...")
        restaurants_data = [
            {
                "name": "Pizza Paradise",
                "description": "Les meilleures pizzas d'Antananarivo",
                "address": "Analakely, Antananarivo",
                "city": "Antananarivo",
                "postal_code": "101",
                "phone": "+261340001111",
                "email": "contact@pizzaparadise.com",
                "cuisine_type": "Italien",
                "lat": -18.8792,
                "lng": 47.5079,
                "owner_idx": 0
            },
            {
                "name": "Burger House",
                "description": "Burgers artisanaux et frites maison",
                "address": "Ankorondrano, Antananarivo",
                "city": "Antananarivo",
                "postal_code": "101",
                "phone": "+261340001112",
                "email": "contact@burgerhouse.com",
                "cuisine_type": "Américain",
                "lat": -18.8892,
                "lng": 47.5179,
                "owner_idx": 0
            },
            {
                "name": "Sushi Master",
                "description": "Cuisine japonaise authentique",
                "address": "Isoraka, Antananarivo",
                "city": "Antananarivo",
                "postal_code": "101",
                "phone": "+261340001113",
                "email": "contact@sushimaster.com",
                "cuisine_type": "Japonais",
                "lat": -18.8692,
                "lng": 47.4979,
                "owner_idx": 1
            }
        ]
        
        restaurants = []
        for data in restaurants_data:
            restaurant = Restaurant(
                name=data["name"],
                description=data["description"],
                address=data["address"],
                city=data["city"],
                postal_code=data["postal_code"],
                phone_number=data["phone"],
                email=data["email"],
                cuisine_type=data["cuisine_type"],
                latitude=data["lat"],
                longitude=data["lng"],
                owner_id=owners[data["owner_idx"]].id,
                is_active=True,
                is_open=True,
                average_delivery_time=30,
                minimum_order=10000.0,  # 10 000 Ar
                delivery_fee=2000.0      # 2 000 Ar
            )
            db.add(restaurant)
            restaurants.append(restaurant)
        
        db.flush()
        print(f"   ✅ {len(restaurants)} restaurants créés")
        
        # ========== 5. CATÉGORIES ==========
        print("\n📂 Création des catégories...")
        categories_data = [
            {"name": "Pizzas", "description": "Pizzas italiennes"},
            {"name": "Burgers", "description": "Hamburgers et sandwichs"},
            {"name": "Sushi", "description": "Cuisine japonaise"},
            {"name": "Boissons", "description": "Boissons fraîches"},
            {"name": "Desserts", "description": "Desserts gourmands"}
        ]
        
        categories = []
        for data in categories_data:
            category = Category(
                name=data["name"],
                description=data["description"],
                is_active=True
            )
            db.add(category)
            categories.append(category)
        
        db.flush()
        print(f"   ✅ {len(categories)} catégories créées")
        
        # ========== 6. PLATS ==========
        print("\n🍕 Création des plats...")
        menu_items_data = [
            # Pizza Paradise
            {
                "name": "Pizza Margherita",
                "description": "Tomate, mozzarella, basilic",
                "price": 25000,
                "category": "Pizza",
                "restaurant_idx": 0,
                "category_idx": 0,
                "is_vegetarian": True
            },
            {
                "name": "Pizza 4 Fromages",
                "description": "Mozzarella, gorgonzola, parmesan, chèvre",
                "price": 30000,
                "category": "Pizza",
                "restaurant_idx": 0,
                "category_idx": 0,
                "is_vegetarian": True
            },
            # Burger House
            {
                "name": "Classic Burger",
                "description": "Steak, salade, tomate, oignon",
                "price": 20000,
                "category": "Burger",
                "restaurant_idx": 1,
                "category_idx": 1,
                "is_vegetarian": False
            },
            {
                "name": "Cheese Burger",
                "description": "Steak, double cheddar, cornichons",
                "price": 22000,
                "category": "Burger",
                "restaurant_idx": 1,
                "category_idx": 1,
                "is_vegetarian": False
            },
            # Sushi Master
            {
                "name": "Sushi Mix (12 pcs)",
                "description": "Assortiment de sushi variés",
                "price": 35000,
                "category": "Sushi",
                "restaurant_idx": 2,
                "category_idx": 2,
                "is_vegetarian": False
            },
            {
                "name": "California Roll (8 pcs)",
                "description": "Avocat, surimi, concombre",
                "price": 18000,
                "category": "Sushi",
                "restaurant_idx": 2,
                "category_idx": 2,
                "is_vegetarian": False
            },
            # Boissons (tous restaurants)
            {
                "name": "Coca-Cola 33cl",
                "description": "Boisson gazeuse",
                "price": 3000,
                "category": "Boisson",
                "restaurant_idx": 0,
                "category_idx": 3,
                "is_vegetarian": True
            },
            {
                "name": "Eau minérale 50cl",
                "description": "Eau plate",
                "price": 2000,
                "category": "Boisson",
                "restaurant_idx": 1,
                "category_idx": 3,
                "is_vegetarian": True
            }
        ]
        
        menu_items = []
        for data in menu_items_data:
            item = MenuItem(
                name=data["name"],
                description=data["description"],
                price=data["price"],
                category=data["category"],
                restaurant_id=restaurants[data["restaurant_idx"]].id,
                category_id=categories[data["category_idx"]].id,
                is_available=True,
                is_vegetarian=data["is_vegetarian"],
                preparation_time=15
            )
            db.add(item)
            menu_items.append(item)
        
        print(f"   ✅ {len(menu_items)} plats créés")
        
        # ========== COMMIT ==========
        db.commit()
        
        print("\n" + "=" * 60)
        print("✅ DATABASE SEEDED SUCCESSFULLY!")
        print("=" * 60)
        print(f"\n📊 Summary:")
        print(f"   - {len(customers)} customers")
        print(f"   - {len(couriers)} couriers")
        print(f"   - {len(owners)} restaurant owners")
        print(f"   - {len(restaurants)} restaurants")
        print(f"   - {len(categories)} categories")
        print(f"   - {len(menu_items)} menu items")
        
        print("\n🔑 Test credentials (for Postman tests):")
        print("   📋 Admin:")
        print("      - admin@fasteat.com / admin123 (username: admin)")
        print("\n   👥 Customers (CLIENT role):")
        print("      - client1@test.com / password123 (username: client1)")
        print("      - client2@test.com / password123 (username: client2)")
        print("      - client3@test.com / password123 (username: client3)")
        print("\n   🏍️  Couriers (COURIER role):")
        print("      - livreur1@test.com / password123 (username: livreur1)")
        print("      - livreur2@test.com / password123 (username: livreur2)")
        print("      - livreur3@test.com / password123 (username: livreur3)")
        print("\n   🏪 Restaurant Owners (RESTAURANT role):")
        print("      - owner1@test.com / password123 (username: owner1)")
        print("      - owner2@test.com / password123 (username: owner2)")
        print("\n   🍽️  Restaurants créés:")
        print(f"      - Pizza Paradise (ID: {restaurants[0].id}) - Italien")
        print(f"      - Burger House (ID: {restaurants[1].id}) - Américain")
        print(f"      - Sushi Master (ID: {restaurants[2].id}) - Japonais")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error seeding database: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
        
    finally:
        db.close()


def main():
    """Point d'entrée principal"""
    print("=" * 60)
    print("🌱 SEED DATABASE WITH TEST DATA")
    print("=" * 60)
    
    # Vérifier la connexion
    print("\n1. Checking database connection...")
    if not check_db_connection():
        print("❌ Database connection failed!")
        print("   Please run: python scripts/init_db.py")
        return False
    
    print("✅ Database connection successful")
    
    # Confirmation
    print("\n⚠️  This will add test data to your database.")
    print("   (existing data will NOT be deleted)")
    print()
    
    confirmation = input("Continue? (yes/no): ").lower().strip()
    
    if confirmation not in ['yes', 'y', 'oui', 'o']:
        print("❌ Operation cancelled")
        return False
    
    # Peupler la base
    success = seed_database()
    
    if success:
        print("\n💡 Next steps:")
        print("   1. Start API server:  uvicorn app.main:app --reload")
        print("   2. Visit API docs:    http://localhost:8000/api/docs")
        print("   3. Test login with:   client1@test.com / password123")
    
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)