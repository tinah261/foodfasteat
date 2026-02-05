"""
Fonctions utilitaires
"""
from datetime import datetime
from typing import Optional, Any


def format_currency(amount: float, currency: str = "EUR") -> str:
    """
    Formate un montant en devise
    
    Args:
        amount: Montant à formater
        currency: Code de la devise (EUR, USD, etc.)
    
    Returns:
        Montant formaté (ex: "12.50 EUR")
    """
    symbols = {
        'EUR': '€',
        'USD': '$',
        'GBP': '£'
    }
    
    symbol = symbols.get(currency, currency)
    
    if currency in ['EUR']:
        return f"{amount:.2f} {symbol}"
    else:
        return f"{symbol}{amount:.2f}"


def format_datetime(dt_string: str, format: str = "%d/%m/%Y %H:%M") -> str:
    """
    Formate une date/heure
    
    Args:
        dt_string: String de date ISO
        format: Format de sortie
    
    Returns:
        Date formatée
    """
    try:
        if not dt_string:
            return "N/A"
        
        # Gérer les différents formats ISO
        dt_string = dt_string.replace('Z', '+00:00')
        dt = datetime.fromisoformat(dt_string)
        
        return dt.strftime(format)
    except:
        return dt_string


def format_distance(distance_km: float) -> str:
    """
    Formate une distance
    
    Args:
        distance_km: Distance en kilomètres
    
    Returns:
        Distance formatée (ex: "500 m" ou "2.5 km")
    """
    if distance_km < 1:
        meters = int(distance_km * 1000)
        return f"{meters} m"
    else:
        return f"{distance_km:.2f} km"


def calculate_percentage(part: float, total: float) -> float:
    """
    Calcule un pourcentage
    
    Args:
        part: Partie
        total: Total
    
    Returns:
        Pourcentage
    """
    if total == 0:
        return 0
    return (part / total) * 100


def get_status_color(status: str) -> str:
    """
    Retourne la couleur associée à un statut
    
    Args:
        status: Statut de la commande
    
    Returns:
        Couleur hexadécimale
    """
    colors = {
        'pending': '#F39C12',      # Orange
        'confirmed': '#3498DB',     # Bleu
        'preparing': '#5DADE2',     # Bleu clair
        'ready': '#F39C12',         # Orange foncé
        'picked_up': '#9B59B6',     # Violet
        'delivering': '#17A2B8',    # Cyan
        'delivered': '#28B463',     # Vert
        'cancelled': '#E74C3C'      # Rouge
    }
    
    return colors.get(status, '#95A5A6')  # Gris par défaut


def get_status_label(status: str) -> str:
    """
    Retourne le label français d'un statut
    
    Args:
        status: Statut en anglais
    
    Returns:
        Label en français
    """
    labels = {
        'pending': 'En attente',
        'confirmed': 'Confirmée',
        'preparing': 'En préparation',
        'ready': 'Prête',
        'picked_up': 'Récupérée',
        'delivering': 'En livraison',
        'delivered': 'Livrée',
        'cancelled': 'Annulée'
    }
    
    return labels.get(status, status.capitalize())


def extract_items(response):
    """
    Extrait les items d'une réponse API de manière robuste
    
    Args:
        response: Réponse de l'API (dict, list ou None)
    
    Returns:
        Liste des items
    """
    if not response:
        return []
    
    if isinstance(response, list):
        # Format direct: [...]
        return response
    
    if isinstance(response, dict):
        # Format paginé: {'items': [...], 'total': X}
        if 'items' in response:
            return response['items']
        
        # Format simple dict (cas d'un seul objet)
        if 'id' in response:
            return [response]
        
        # Autre format possible
        return []
    
    return []

def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """
    Tronque un texte
    
    Args:
        text: Texte à tronquer
        max_length: Longueur maximale
        suffix: Suffixe à ajouter
    
    Returns:
        Texte tronqué
    """
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def safe_get(dictionary: dict, *keys, default=None) -> Any:
    """
    Récupération sécurisée dans un dictionnaire imbriqué
    
    Args:
        dictionary: Dictionnaire source
        *keys: Clés successives
        default: Valeur par défaut
    
    Returns:
        Valeur trouvée ou default
    """
    current = dictionary
    
    for key in keys:
        if isinstance(current, dict):
            current = current.get(key)
            if current is None:
                return default
        else:
            return default
    
    return current if current is not None else default


def format_phone(phone: str) -> str:
    """
    Formate un numéro de téléphone
    
    Args:
        phone: Numéro brut
    
    Returns:
        Numéro formaté
    """
    if not phone:
        return "N/A"
    
    # Supprimer tous les caractères non numériques sauf le +
    cleaned = ''.join(c for c in phone if c.isdigit() or c == '+')
    
    # Format Madagascar: +261 XX XXX XXXX
    if cleaned.startswith('+261') and len(cleaned) == 13:
        return f"{cleaned[:4]} {cleaned[4:6]} {cleaned[6:9]} {cleaned[9:]}"
    
    # Format international générique
    if cleaned.startswith('+'):
        return f"{cleaned[:4]} {cleaned[4:]}"
    
    return phone


def get_payment_method_label(method: str) -> str:
    """
    Retourne le label d'un mode de paiement
    
    Args:
        method: Code du mode de paiement
    
    Returns:
        Label en français
    """
    labels = {
        'card': 'Carte bancaire',
        'cash': 'Espèces',
        'mobile_money': 'Mobile Money'
    }
    
    return labels.get(method, method.capitalize())


def time_ago(dt_string: str) -> str:
    """
    Calcule le temps écoulé depuis une date
    
    Args:
        dt_string: String de date ISO
    
    Returns:
        Temps écoulé formaté (ex: "il y a 5 minutes")
    """
    try:
        if not dt_string:
            return "N/A"
        
        dt_string = dt_string.replace('Z', '+00:00')
        dt = datetime.fromisoformat(dt_string)
        now = datetime.now(dt.tzinfo)
        
        diff = now - dt
        
        seconds = diff.total_seconds()
        
        if seconds < 60:
            return "à l'instant"
        elif seconds < 3600:
            minutes = int(seconds / 60)
            return f"il y a {minutes} min"
        elif seconds < 86400:
            hours = int(seconds / 3600)
            return f"il y a {hours}h"
        else:
            days = int(seconds / 86400)
            return f"il y a {days}j"
    except:
        return dt_string