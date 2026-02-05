"""
Script pour donner tous les privilèges à fooduser
"""
import psycopg2
import sys


def grant_all_privileges():
    print("=" * 60)
    print("🔐 Granting All Privileges to fooduser")
    print("=" * 60)
    
    try:
        # Connexion en tant que postgres (superuser)
        print("\n1. Connecting as postgres superuser...")
        conn = psycopg2.connect(
            host='localhost',
            port=5432,
            database='foodfastdelivery',
            user='postgres',
            password='postgres'
        )
        conn.autocommit = True
        cursor = conn.cursor()
        print("   ✅ Connected")
        
        # Donner tous les privilèges
        print("\n2. Granting privileges on database...")
        cursor.execute("GRANT ALL PRIVILEGES ON DATABASE foodfastdelivery TO fooduser;")
        print("   ✅ Database privileges granted")
        
        print("\n3. Granting privileges on schema public...")
        cursor.execute("GRANT ALL ON SCHEMA public TO fooduser;")
        cursor.execute("GRANT CREATE ON SCHEMA public TO fooduser;")
        cursor.execute("GRANT USAGE ON SCHEMA public TO fooduser;")
        print("   ✅ Schema privileges granted")
        
        print("\n4. Granting privileges on all tables...")
        cursor.execute("GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO fooduser;")
        print("   ✅ Table privileges granted")
        
        print("\n5. Granting privileges on all sequences...")
        cursor.execute("GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO fooduser;")
        print("   ✅ Sequence privileges granted")
        
        print("\n6. Setting default privileges for future objects...")
        cursor.execute("""
            ALTER DEFAULT PRIVILEGES IN SCHEMA public 
            GRANT ALL ON TABLES TO fooduser;
        """)
        cursor.execute("""
            ALTER DEFAULT PRIVILEGES IN SCHEMA public 
            GRANT ALL ON SEQUENCES TO fooduser;
        """)
        cursor.execute("""
            ALTER DEFAULT PRIVILEGES IN SCHEMA public 
            GRANT ALL ON FUNCTIONS TO fooduser;
        """)
        cursor.execute("""
            ALTER DEFAULT PRIVILEGES IN SCHEMA public 
            GRANT ALL ON TYPES TO fooduser;
        """)
        print("   ✅ Default privileges set")
        
        print("\n7. Making fooduser owner of schema public (optional but recommended)...")
        try:
            # Révoquer du propriétaire actuel si nécessaire
            cursor.execute("ALTER SCHEMA public OWNER TO fooduser;")
            print("   ✅ Schema ownership transferred")
        except Exception as e:
            print(f"   ⚠️  Could not transfer ownership: {e}")
            print("   (This is optional, privileges should still work)")
        
        # Tester
        print("\n8. Testing privileges...")
        cursor.execute("""
            SELECT has_schema_privilege('fooduser', 'public', 'CREATE') as can_create,
                   has_schema_privilege('fooduser', 'public', 'USAGE') as can_use;
        """)
        result = cursor.fetchone()
        
        if result[0] and result[1]:
            print("   ✅ fooduser can CREATE and USE schema public")
        else:
            print("   ❌ Privileges verification failed")
            print(f"      CREATE: {result[0]}, USAGE: {result[1]}")
        
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 60)
        print("✅ All privileges granted successfully!")
        print("=" * 60)
        print("\n🚀 You can now run: python scripts/init_db.py")
        
        return True
        
    except psycopg2.OperationalError as e:
        print(f"\n❌ Connection error: {e}")
        print("\n💡 Make sure PostgreSQL is running and postgres password is correct")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = grant_all_privileges()
    sys.exit(0 if success else 1)