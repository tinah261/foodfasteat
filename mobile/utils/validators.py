"""
Fonctions de validation
"""
import re


class Validators:
    """Utilitaires de validation"""
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Valide une adresse email"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Valide un numéro de téléphone"""
        pattern = r'^\+?[\d\s\-()]{8,20}$'
        return bool(re.match(pattern, phone))
    
    @staticmethod
    def validate_password(password: str) -> tuple[bool, str]:
        """
        Valide un mot de passe
        
        Returns:
            Tuple (is_valid, error_message)
        """
        if len(password) < 6:
            return False, "Le mot de passe doit contenir au moins 6 caractères"
        
        if len(password) > 100:
            return False, "Le mot de passe est trop long"
        
        return True, ""
    
    @staticmethod
    def validate_required(value: str, field_name: str = "Ce champ") -> tuple[bool, str]:
        """Valide qu'un champ est rempli"""
        if not value or not value.strip():
            return False, f"{field_name} est requis"
        return True, ""
    
    @staticmethod
    def validate_min_length(value: str, min_length: int, field_name: str = "Ce champ") -> tuple[bool, str]:
        """Valide la longueur minimale"""
        if len(value) < min_length:
            return False, f"{field_name} doit contenir au moins {min_length} caractères"
        return True, ""
    
    @staticmethod
    def validate_coordinates(latitude: float, longitude: float) -> bool:
        """Valide des coordonnées GPS"""
        return -90 <= latitude <= 90 and -180 <= longitude <= 180