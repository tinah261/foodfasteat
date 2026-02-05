"""
Script pour initialiser la base de données
"""
import sys
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import init_db, check_db_connection, engine
from app.config import settings
from sqlalchemy import text


def create_postgis_extension():
    """Crée l'extension PostGIS si elle n'existe pas"""
    try:
        with engine.connect() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
            conn.commit()
            print("✅ PostGIS extension enabled")
    except Exception as e:
        print(f"⚠️  Warning: Could not create PostGIS extension: {e}")
        print("   Please run manually: CREATE EXTENSION IF NOT EXISTS postgis;")


def main():
    """Initialise la base de données"""
    print("=" * 60)
    print("🚀 Initializing Food Delivery Database")
    print("=" * 60)
    
    # 1. Vérifier la connexion
    print("\n1. Checking database connection...")
    if not check_db_connection():
        print("❌ Database connection failed!")
        print(f"   URL: {settings.DATABASE_URL}")
        print("\n💡 Please ensure:")
        print("   - PostgreSQL is running")
        print("   - Database exists")
        print("   - Credentials are correct in .env")
        return False
    
    print("✅ Database connection successful")
    
    # 2. Créer l'extension PostGIS
    print("\n2. Creating PostGIS extension...")
    create_postgis_extension()
    
    # 3. Créer les tables
    print("\n3. Creating database tables...")
    try:
        init_db()
        print("✅ All tables created successfully")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # 4. Récapitulatif
    print("\n" + "=" * 60)
    print("🎉 Database initialized successfully!")
    print("=" * 60)
    print("\n📝 Next steps:")
    print("   1. Create admin user:    python scripts/create_admin.py")
    print("   2. Seed test data:       python scripts/seed_data.py")
    print("   3. Start API server:     uvicorn app.main:app --reload")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)