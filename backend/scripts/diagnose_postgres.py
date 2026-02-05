"""
Script de diagnostic pour tester le hashing de password
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

print("=" * 60)
print("🔍 DIAGNOSTIC DU HASHING DE PASSWORD")
print("=" * 60)

# Test 1: Import des modules
print("\n1. Test des imports...")
try:
    from passlib.context import CryptContext
    print("   ✅ passlib importé")
except Exception as e:
    print(f"   ❌ Erreur import passlib: {e}")
    sys.exit(1)

try:
    from app.core.security import get_password_hash
    print("   ✅ get_password_hash importé")
except Exception as e:
    print(f"   ❌ Erreur import get_password_hash: {e}")
    sys.exit(1)

# Test 2: Tester directement avec passlib
print("\n2. Test direct avec passlib...")
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
test_password = "admin123"

print(f"   Password: '{test_password}'")
print(f"   Longueur: {len(test_password)} caractères")
print(f"   Bytes: {len(test_password.encode('utf-8'))} bytes")

try:
    hashed = pwd_context.hash(test_password)
    print(f"   ✅ Hash réussi: {hashed[:60]}...")
except Exception as e:
    print(f"   ❌ Erreur: {e}")
    import traceback
    traceback.print_exc()

# Test 3: Tester avec get_password_hash
print("\n3. Test avec get_password_hash()...")
try:
    hashed2 = get_password_hash(test_password)
    print(f"   ✅ Hash réussi: {hashed2[:60]}...")
except Exception as e:
    print(f"   ❌ Erreur: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Vérifier la version de bcrypt
print("\n4. Versions des modules...")
try:
    import bcrypt
    print(f"   bcrypt version: {bcrypt.__version__ if hasattr(bcrypt, '__version__') else 'inconnue'}")
except:
    print("   ⚠️  Version bcrypt non disponible")

try:
    import passlib
    print(f"   passlib version: {passlib.__version__ if hasattr(passlib, '__version__') else 'inconnue'}")
except:
    print("   ⚠️  Version passlib non disponible")

print("\n" + "=" * 60)
print("🏁 FIN DU DIAGNOSTIC")
print("=" * 60)