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

# Labels de statuts (pour affichage)
ORDER_STATUS_LABELS = {
    ORDER_STATUS_PENDING: "En attente",
    ORDER_STATUS_CONFIRMED: "Confirmée",
    ORDER_STATUS_PREPARING: "En préparation",
    ORDER_STATUS_READY: "Prête",
    ORDER_STATUS_PICKED_UP: "Récupérée",
    ORDER_STATUS_DELIVERING: "En livraison",
    ORDER_STATUS_DELIVERED: "Livrée",
    ORDER_STATUS_CANCELLED: "Annulée",
}

# Couleurs par statut
ORDER_STATUS_COLORS = {
    ORDER_STATUS_PENDING: (1, 0.7, 0, 1),  # Orange
    ORDER_STATUS_CONFIRMED: (0.2, 0.6, 1, 1),  # Bleu
    ORDER_STATUS_PREPARING: (0.5, 0.5, 1, 1),  # Bleu clair
    ORDER_STATUS_READY: (1, 0.5, 0, 1),  # Orange foncé
    ORDER_STATUS_PICKED_UP: (0.8, 0.4, 1, 1),  # Violet
    ORDER_STATUS_DELIVERING: (0.2, 0.8, 1, 1),  # Cyan
    ORDER_STATUS_DELIVERED: (0.2, 0.8, 0.2, 1),  # Vert
    ORDER_STATUS_CANCELLED: (1, 0.2, 0.2, 1),  # Rouge
}

# Rôles utilisateurs
ROLE_CLIENT = "client"
ROLE_RESTAURANT = "restaurant"
ROLE_COURIER = "courier"
ROLE_ADMIN = "admin"

# Méthodes de paiement
PAYMENT_METHOD_CARD = "card"
PAYMENT_METHOD_CASH = "cash"
PAYMENT_METHOD_MOBILE_MONEY = "mobile_money"

PAYMENT_METHOD_LABELS = {
    PAYMENT_METHOD_CARD: "Carte bancaire",
    PAYMENT_METHOD_CASH: "Espèces",
    PAYMENT_METHOD_MOBILE_MONEY: "Mobile Money",
}

# Types de véhicules
VEHICLE_TYPE_BICYCLE = "bicycle"
VEHICLE_TYPE_MOTORCYCLE = "motorcycle"
VEHICLE_TYPE_CAR = "car"
VEHICLE_TYPE_SCOOTER = "scooter"

VEHICLE_TYPE_LABELS = {
    VEHICLE_TYPE_BICYCLE: "Vélo",
    VEHICLE_TYPE_MOTORCYCLE: "Moto",
    VEHICLE_TYPE_CAR: "Voiture",
    VEHICLE_TYPE_SCOOTER: "Scooter",
}