# 🍕 Food Delivery API - Backend

API REST complète pour une application de livraison de repas à domicile, construite avec FastAPI et PostgreSQL/PostGIS.

## 📋 Table des matières

- [Fonctionnalités](#fonctionnalités)
- [Stack Technique](#stack-technique)
- [Installation](#installation)
- [Configuration](#configuration)
- [Utilisation](#utilisation)
- [API Documentation](#api-documentation)
- [WebSocket](#websocket)
- [Tests](#tests)
- [Migrations](#migrations)
- [Déploiement](#déploiement)

## ✨ Fonctionnalités

### Authentification & Autorisation
- ✅ Inscription multi-rôles (Client, Restaurant, Livreur, Admin)
- ✅ Connexion avec JWT
- ✅ Gestion des permissions par rôle

### Gestion des Restaurants
- ✅ CRUD complet des restaurants
- ✅ Géolocalisation avec PostGIS
- ✅ Gestion du menu (items, catégories, disponibilité)
- ✅ Filtres (ville, type de cuisine, note, statut)

### Système de Commandes
- ✅ Création de commandes avec panier
- ✅ **Calcul automatique de distance avec geopy**
- ✅ **Calcul dynamique des frais de livraison**
- ✅ Validation de distance maximale (20km)
- ✅ Gestion des statuts (8 états)
- ✅ Paiement (carte, cash, mobile money)

### Gestion des Livreurs
- ✅ Profils livreurs avec véhicules
- ✅ **Attribution automatique intelligente** (algorithme de scoring)
- ✅ Suivi GPS en temps réel
- ✅ Statistiques de performance

### Évaluations
- ✅ Notes multi-critères (restaurant, livreur, qualité)
- ✅ Commentaires
- ✅ Calcul automatique des moyennes

### Temps Réel (WebSocket)
- ✅ Suivi de commande en direct
- ✅ Notifications instantanées
- ✅ Position du livreur en temps réel
- ✅ Système de canaux (subscribe/unsubscribe)

## 🛠 Stack Technique
```
- Python 3.10+
- FastAPI 0.109.0
- SQLAlchemy 2.0 + Alembic
- PostgreSQL 14+ avec PostGIS
- Tornado (WebSocket)
- geopy (calcul de distance)
- JWT (authentification)
- Pydantic (validation)
- pytest (tests)
```

## 📦 Installation

### Prérequis
```bash
# Python 3.10+
python --version

# PostgreSQL avec PostGIS
sudo apt install postgresql postgresql-contrib postgis

# Créer la base de données
sudo -u postgres psql
CREATE DATABASE food_delivery;
CREATE USER food_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE food_delivery TO food_user;
\c food_delivery
CREATE EXTENSION postgis;
\q
```

### Installation des dépendances
```bash
# Cloner le projet
git clone <repo-url>
cd backend

# Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt
```

## ⚙️ Configuration

### 1. Variables d'environnement

Créer un fichier `.env` à la racine de `backend/` :
```env
# Application
APP_NAME=Food Delivery API
DEBUG=True

# Database
DATABASE_URL=postgresql://food_user:your_password@localhost:5432/food_delivery

# JWT
SECRET_KEY=your-super-secret-key-min-32-characters
ACCESS_TOKEN_EXPIRE_MINUTES=30

# WebSocket
WEBSOCKET_PORT=8765
WEBSOCKET_HOST=0.0.0.0

# Delivery Settings
MAX_DELIVERY_DISTANCE_KM=20.0
BASE_DELIVERY_FEE=2.0
DELIVERY_FEE_PER_KM=0.5
```

### 2. Initialiser la base de données
```bash
# Migrations Alembic
alembic upgrade head

# Ou créer directement les tables
python -c "from app.database import init_db; init_db()"
```

### 3. Créer un utilisateur admin
```bash
python scripts/create_admin.py
```

## 🚀 Utilisation

### Démarrer l'API
```bash
# Développement (avec hot-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Démarrer le serveur WebSocket
```bash
# Dans un autre terminal
python -m app.websocket.server
```

### Accéder à la documentation
```
API Docs (Swagger): http://localhost:8000/api/docs
ReDoc: http://localhost:8000/api/redoc
Health Check: http://localhost:8000/health
```

## 📖 API Documentation

### Endpoints principaux

#### Authentication
```
POST   /api/auth/register    - Inscription
POST   /api/auth/login       - Connexion
GET    /api/auth/me          - Utilisateur actuel
POST   /api/auth/logout      - Déconnexion
```

#### Restaurants
```
POST   /api/restaurants/                    - Créer restaurant
GET    /api/restaurants/                    - Liste restaurants
GET    /api/restaurants/{id}                - Détails restaurant
PUT    /api/restaurants/{id}                - Modifier restaurant
PATCH  /api/restaurants/{id}/toggle-status  - Ouvrir/Fermer
DELETE /api/restaurants/{id}                - Supprimer restaurant
```

#### Menu
```
POST   /api/menu/restaurants/{id}/menu      - Ajouter item
GET    /api/menu/restaurants/{id}/menu      - Menu complet
GET    /api/menu/menu/{id}                  - Détails item
PUT    /api/menu/menu/{id}                  - Modifier item
PATCH  /api/menu/menu/{id}/toggle-availability - Activer/Désactiver
DELETE /api/menu/menu/{id}                  - Supprimer item
```

#### Orders
```
POST   /api/orders/                 - Créer commande
GET    /api/orders/                 - Mes commandes
GET    /api/orders/{id}             - Détails commande
PATCH  /api/orders/{id}/status      - Changer statut
DELETE /api/orders/{id}             - Annuler commande
```

#### Couriers
```
POST   /api/couriers/                           - Créer profil
GET    /api/couriers/me                         - Mon profil
GET    /api/couriers/                           - Liste livreurs
PATCH  /api/couriers/{id}/location              - Mettre à jour position
PATCH  /api/couriers/{id}/toggle-availability   - Online/Offline
```

#### Ratings
```
POST   /api/ratings/                       - Créer évaluation
GET    /api/ratings/restaurants/{id}       - Notes restaurant
GET    /api/ratings/couriers/{id}          - Notes livreur
PUT    /api/ratings/{id}                   - Modifier évaluation
DELETE /api/ratings/{id}                   - Supprimer évaluation
```

### Exemple de requête
```bash
# Créer une commande avec calcul automatique de distance
curl -X POST "http://localhost:8000/api/orders/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": 1,
    "delivery_address": "Analakely, Antananarivo",
    "delivery_city": "Antananarivo",
    "delivery_latitude": -18.8800,
    "delivery_longitude": 47.5100,
    "customer_phone": "+261340000001",
    "payment_method": "card",
    "items": [
      {"menu_item_id": 1, "quantity": 2}
    ]
  }'
```

## 🔌 WebSocket

### Connexion
```javascript
const ws = new WebSocket('ws://localhost:8765/ws');

// Authentification
ws.send(JSON.stringify({
  type: 'authenticate',
  token: 'YOUR_JWT_TOKEN'
}));

// S'abonner à une commande
ws.send(JSON.stringify({
  type: 'subscribe',
  channel: 'order_123'
}));
```

### Événements
```javascript
ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  switch(data.type) {
    case 'order_update':
      console.log('Commande mise à jour:', data);
      break;
    case 'courier_location_update':
      console.log('Position livreur:', data.latitude, data.longitude);
      break;
  }
};
```

## 🧪 Tests
```bash
# Lancer tous les tests
pytest

# Avec couverture
pytest --cov=app --cov-report=html

# Tests spécifiques
pytest tests/test_api/test_auth.py
pytest tests/test_services/test_distance_calculator.py

# Mode verbose
pytest -v
```

## 🗄️ Migrations
```bash
# Créer une nouvelle migration
alembic revision --autogenerate -m "Description"

# Appliquer les migrations
alembic upgrade head

# Revenir en arrière
alembic downgrade -1

# Voir l'historique
alembic history
```

## 📊 Structure du Projet
```
backend/
├── app/
│   ├── api/v1/          # Routes API
│   ├── core/            # Security, config
│   ├── models/          # Modèles SQLAlchemy
│   ├── schemas/         # Schemas Pydantic
│   ├── services/        # Logique métier
│   ├── websocket/       # WebSocket Tornado
│   ├── utils/           # Utilitaires
│   ├── config.py        # Configuration
│   ├── database.py      # DB connection
│   └── main.py          # Point d'entrée
├── alembic/             # Migrations
├── tests/               # Tests
├── requirements.txt
└── README.md
```

## 🚀 Déploiement

### Docker (Recommandé)
```bash
# Build
docker build -t food-delivery-api .

# Run
docker run -p 8000:8000 -p 8765:8765 food-delivery-api
```

### Serveur
```bash
# Avec Gunicorn + Uvicorn workers
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

## 📝 License

MIT License

## 👨‍💻 Auteur

Votre Nom - UPA 2026

## 🤝 Contribution

Les contributions sont les bienvenues ! Veuillez :
1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit (`git commit -m 'Add AmazingFeature'`)
4. Push (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request