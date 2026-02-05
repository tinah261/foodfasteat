"""
Fonctions utilitaires générales
"""
import random
import string
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional


def generate_random_string(length: int = 8, include_digits: bool = True) -> str:
    """
    Génère une chaîne aléatoire
    
    Args:
        length: Longueur de la chaîne
        include_digits: Inclure des chiffres
        
    Returns:
        Chaîne aléatoire
    """
    chars = string.ascii_uppercase
    if include_digits:
        chars += string.digits
    
    return ''.join(random.choices(chars, k=length))


def generate_order_number() -> str:
    """Génère un numéro de commande unique"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_suffix = generate_random_string(4)
    return f"ORD-{timestamp}-{random_suffix}"


def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """
    Divise une liste en chunks
    
    Args:
        lst: Liste à diviser
        chunk_size: Taille de chaque chunk
        
    Returns:
        Liste de chunks
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def merge_dicts(*dicts: Dict) -> Dict:
    """
    Fusionne plusieurs dictionnaires
    
    Args:
        *dicts: Dictionnaires à fusionner
        
    Returns:
        Dictionnaire fusionné
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result


def is_business_hours(hour: int = None) -> bool:
    """
    Vérifie si c'est les heures d'ouverture (9h-22h)
    
    Args:
        hour: Heure à vérifier (utilise l'heure actuelle si None)
        
    Returns:
        True si heures d'ouverture
    """
    if hour is None:
        hour = datetime.now().hour
    
    return 9 <= hour < 22


def calculate_delivery_window(
    estimated_time: int,
    buffer_minutes: int = 10
) -> tuple[datetime, datetime]:
    """
    Calcule la fenêtre de livraison
    
    Args:
        estimated_time: Temps estimé en minutes
        buffer_minutes: Marge de temps
        
    Returns:
        Tuple (heure_min, heure_max)
    """
    now = datetime.now()
    
    min_time = now + timedelta(minutes=estimated_time - buffer_minutes)
    max_time = now + timedelta(minutes=estimated_time + buffer_minutes)
    
    return min_time, max_time


def get_time_ago(dt: datetime) -> str:
    """
    Retourne le temps écoulé depuis une date
    
    Args:
        dt: DateTime
        
    Returns:
        Temps écoulé formaté (ex: "il y a 5 minutes")
    """
    now = datetime.utcnow()
    diff = now - dt
    
    seconds = diff.total_seconds()
    
    if seconds < 60:
        return "à l'instant"
    
    minutes = int(seconds / 60)
    if minutes < 60:
        return f"il y a {minutes} min"
    
    hours = int(minutes / 60)
    if hours < 24:
        return f"il y a {hours}h"
    
    days = int(hours / 24)
    if days < 30:
        return f"il y a {days}j"
    
    months = int(days / 30)
    return f"il y a {months} mois"