"""
Validateurs personnalisés
"""
import re
from typing import Optional


def validate_phone_number(phone: str) -> bool:
    """
    Valide un numéro de téléphone
    Format accepté: +XXX XXXXXXXXX ou XXXXXXXXXX
    """
    pattern = r'^\+?[\d\s\-()]{8,20}$'
    return bool(re.match(pattern, phone))


def validate_email(email: str) -> bool:
    """Valide une adresse email"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_coordinates(latitude: float, longitude: float) -> bool:
    """Valide des coordonnées GPS"""
    return -90 <= latitude <= 90 and -180 <= longitude <= 180


def validate_postal_code(postal_code: str, country: str = "MG") -> bool:
    """Valide un code postal selon le pays"""
    # Madagascar: 3 digits
    if country == "MG":
        return bool(re.match(r'^\d{3}$', postal_code))
    return True  # Accepter tout pour les autres pays


def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Valide la force d'un mot de passe
    
    Returns:
        Tuple (is_valid, error_message)
    """
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    
    if len(password) > 100:
        return False, "Password is too long"
    
    # Au moins une lettre et un chiffre (optionnel, peut être activé)
    # if not re.search(r'[A-Za-z]', password):
    #     return False, "Password must contain at least one letter"
    # if not re.search(r'\d', password):
    #     return False, "Password must contain at least one digit"
    
    return True, ""


def sanitize_filename(filename: str) -> str:
    """
    Nettoie un nom de fichier
    """
    # Retirer les caractères spéciaux
    filename = re.sub(r'[^\w\s.-]', '', filename)
    # Remplacer les espaces par des underscores
    filename = re.sub(r'\s+', '_', filename)
    return filename.lower()