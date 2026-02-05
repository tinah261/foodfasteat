"""
Fonctions de formatage
"""
from datetime import datetime
from typing import Optional


class Formatters:
    """Utilitaires de formatage"""
    
    @staticmethod
    def format_currency(amount: float, currency: str = "€") -> str:
        """Formate un montant en devise"""
        return f"{amount:.2f} {currency}"
    
    @staticmethod
    def format_distance(distance_km: float) -> str:
        """Formate une distance"""
        if distance_km < 1:
            return f"{int(distance_km * 1000)} m"
        return f"{distance_km:.2f} km"
    
    @staticmethod
    def format_duration(minutes: int) -> str:
        """Formate une durée"""
        if minutes < 60:
            return f"{minutes} min"
        
        hours = minutes // 60
        mins = minutes % 60
        
        if mins == 0:
            return f"{hours}h"
        
        return f"{hours}h{mins:02d}"
    
    @staticmethod
    def format_datetime(dt_string: str, format: str = "%d/%m/%Y %H:%M") -> str:
        """Formate une date/heure"""
        try:
            dt = datetime.fromisoformat(dt_string.replace('Z', '+00:00'))
            return dt.strftime(format)
        except:
            return dt_string
    
    @staticmethod
    def format_phone(phone: str) -> str:
        """Formate un numéro de téléphone"""
        # Retirer tous les caractères non numériques sauf +
        phone = ''.join(c for c in phone if c.isdigit() or c == '+')
        
        # Format Madagascar: +261 XX XXX XXXX
        if phone.startswith('+261') and len(phone) == 13:
            return f"+261 {phone[4:6]} {phone[6:9]} {phone[9:]}"
        
        return phone
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
        """Tronque un texte"""
        if len(text) <= max_length:
            return text
        
        return text[:max_length - len(suffix)] + suffix
    
    @staticmethod
    def time_ago(dt_string: str) -> str:
        """Retourne le temps écoulé"""
        try:
            dt = datetime.fromisoformat(dt_string.replace('Z', '+00:00'))
            now = datetime.now(dt.tzinfo)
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
        except:
            return dt_string