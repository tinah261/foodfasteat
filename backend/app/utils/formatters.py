"""
Formateurs pour l'affichage des données
"""
from datetime import datetime
from typing import Optional


def format_currency(amount: float, currency: str = "EUR") -> str:
    """
    Formate un montant en devise
    
    Args:
        amount: Montant
        currency: Devise (EUR, USD, etc.)
        
    Returns:
        Montant formaté
    """
    symbols = {
        "EUR": "€",
        "USD": "$",
        "MGA": "Ar"  # Ariary (Madagascar)
    }
    
    symbol = symbols.get(currency, currency)
    return f"{amount:.2f} {symbol}"


def format_distance(distance_km: float) -> str:
    """
    Formate une distance
    
    Args:
        distance_km: Distance en kilomètres
        
    Returns:
        Distance formatée
    """
    if distance_km < 1:
        return f"{int(distance_km * 1000)} m"
    return f"{distance_km:.2f} km"


def format_duration(minutes: int) -> str:
    """
    Formate une durée
    
    Args:
        minutes: Durée en minutes
        
    Returns:
        Durée formatée
    """
    if minutes < 60:
        return f"{minutes} min"
    
    hours = minutes // 60
    mins = minutes % 60
    
    if mins == 0:
        return f"{hours}h"
    
    return f"{hours}h{mins:02d}"


def format_datetime(dt: Optional[datetime], format: str = "%d/%m/%Y %H:%M") -> str:
    """
    Formate une date/heure
    
    Args:
        dt: DateTime
        format: Format de sortie
        
    Returns:
        Date formatée
    """
    if dt is None:
        return "N/A"
    
    return dt.strftime(format)


def format_phone_number(phone: str) -> str:
    """
    Formate un numéro de téléphone
    
    Args:
        phone: Numéro de téléphone
        
    Returns:
        Numéro formaté
    """
    # Retirer tous les caractères non numériques sauf +
    phone = ''.join(c for c in phone if c.isdigit() or c == '+')
    
    # Format Madagascar: +261 XX XXX XXXX
    if phone.startswith('+261') and len(phone) == 13:
        return f"+261 {phone[4:6]} {phone[6:9]} {phone[9:]}"
    
    return phone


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
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix