"""
Constantes de l'application
"""

# Statuts de commande
ORDER_STATUS_PENDING = "pending"
ORDER_STATUS_CONFIRMED = "confirmed"
ORDER_STATUS_PREPARING = "preparing"
ORDER_STATUS_READY = "ready"
ORDER_STATUS_PICKED_UP = "picked_up"
ORDER_STATUS_DELIVERING = "delivering"
ORDER_STATUS_DELIVERED = "delivered"
ORDER_STATUS_CANCELLED = "cancelled"

# Rôles utilisateurs
ROLE_CLIENT = "client"
ROLE_RESTAURANT = "restaurant"
ROLE_COURIER = "courier"
ROLE_ADMIN = "admin"

# Méthodes de paiement
PAYMENT_METHOD_CARD = "card"
PAYMENT_METHOD_CASH = "cash"
PAYMENT_METHOD_MOBILE_MONEY = "mobile_money"

# Types de véhicules
VEHICLE_TYPE_BICYCLE = "bicycle"
VEHICLE_TYPE_MOTORCYCLE = "motorcycle"
VEHICLE_TYPE_CAR = "car"
VEHICLE_TYPE_SCOOTER = "scooter"

# Events WebSocket
WS_EVENT_ORDER_CREATED = "order_created"
WS_EVENT_ORDER_CONFIRMED = "order_confirmed"
WS_EVENT_ORDER_PREPARING = "order_preparing"
WS_EVENT_ORDER_READY = "order_ready"
WS_EVENT_ORDER_PICKED_UP = "order_picked_up"
WS_EVENT_ORDER_DELIVERING = "order_delivering"
WS_EVENT_ORDER_DELIVERED = "order_delivered"
WS_EVENT_ORDER_CANCELLED = "order_cancelled"
WS_EVENT_COURIER_LOCATION_UPDATE = "courier_location_update"

# Limites
MAX_FILE_SIZE_MB = 5
MAX_UPLOAD_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

# Formats d'image autorisés
ALLOWED_IMAGE_FORMATS = ["jpg", "jpeg", "png", "webp"]