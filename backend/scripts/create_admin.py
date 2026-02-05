"""
Script pour créer un utilisateur admin
"""
import sys
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import SessionLocal, init_db
from app.models.user import User, UserRole
from app.core.security import get_password_hash


def create_admin():
    """Crée un utilisateur admin"""
    init_db()
    db = SessionLocal()
    
    try:
        # Vérifier si admin existe déjà
        existing_admin = db.query(User).filter(
            User.username == "admin"
        ).first()
        
        if existing_admin:
            print("❌ Admin user already exists!")
            return
        
        # Créer admin
        admin = User(
            email="admin@fooddelivery.com",
            username="admin",
            hashed_password=get_password_hash("admin123"),
            full_name="System Administrator",
            phone="+261340000000",
            role=UserRole.ADMIN,
            is_active=True,
            is_verified=True
        )
        
        db.add(admin)
        db.commit()
        
        print("✅ Admin user created successfully!")
        print("   Username: admin")
        print("   Password: admin123")
        print("   Email: admin@fooddelivery.com")
        
    except Exception as e:
        print(f"❌ Error creating admin: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    create_admin()