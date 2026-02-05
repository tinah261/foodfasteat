"""
Test des endpoints avec authentification
"""
import requests

API_BASE_URL = 'http://localhost:8000'

# 1. Login
print("🔐 Test Login...")
response = requests.post(
    f'{API_BASE_URL}/api/auth/login',
    data={'username': 'admin', 'password': 'admin123'}
)

if response.status_code == 200:
    token = response.json()['access_token']
    print(f"✅ Token obtenu: {token[:50]}...")
else:
    print(f"❌ Login échoué: {response.status_code}")
    print(response.text)
    exit(1)

# 2. Test /api/orders/ SANS token
print("\n📦 Test /api/orders/ SANS token...")
response = requests.get(f'{API_BASE_URL}/api/orders/?skip=0&limit=10')
print(f"   Status: {response.status_code}")

if response.status_code != 200:
    print(f"   ✅ Correct: Authentification requise")
else:
    print(f"   ⚠️ Endpoint public")

# 3. Test /api/orders/ AVEC token
print("\n📦 Test /api/orders/ AVEC token...")
response = requests.get(
    f'{API_BASE_URL}/api/orders/?skip=0&limit=10',
    headers={'Authorization': f'Bearer {token}'}
)
print(f"   Status: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    print(f"   ✅ Succès: {len(data.get('items', []))} commandes")
elif response.status_code == 422:
    print(f"   ❌ Erreur 422: Paramètres invalides")
    print(f"   Détails: {response.json()}")
else:
    print(f"   ❌ Erreur: {response.text}")

# 4. Test /api/users/ AVEC token
print("\n👥 Test /api/users/ AVEC token...")
response = requests.get(
    f'{API_BASE_URL}/api/users/?skip=0&limit=10',
    headers={'Authorization': f'Bearer {token}'}
)
print(f"   Status: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    print(f"   ✅ Succès: {len(data.get('items', []))} utilisateurs")
elif response.status_code == 422:
    print(f"   ❌ Erreur 422: Paramètres invalides")
    print(f"   Détails: {response.json()}")
elif response.status_code == 403:
    print(f"   ❌ Erreur 403: Permissions insuffisantes (admin requis)")
else:
    print(f"   ❌ Erreur: {response.text}")

# 5. Test avec paramètres invalides
print("\n⚠️ Test avec paramètres invalides...")
response = requests.get(
    f'{API_BASE_URL}/api/orders/?skip=-1&limit=5000',  # Invalides
    headers={'Authorization': f'Bearer {token}'}
)
print(f"   Status: {response.status_code}")

if response.status_code == 422:
    print(f"   ✅ Validation correcte")
    print(f"   Détails: {response.json()}")