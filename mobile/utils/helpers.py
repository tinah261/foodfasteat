"""
Fonctions utilitaires générales
"""
from typing import List, Any, Dict
import random
import string


class Helpers:
    """Utilitaires généraux"""
    
    @staticmethod
    def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
        """Divise une liste en chunks"""
        return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]
    
    @staticmethod
    def generate_random_string(length: int = 8) -> str:
        """Génère une chaîne aléatoire"""
        chars = string.ascii_uppercase + string.digits
        return ''.join(random.choices(chars, k=length))
    
    @staticmethod
    def safe_get(dictionary: Dict, *keys, default=None):
        """Récupère une valeur de manière sécurisée dans un dict imbriqué"""
        result = dictionary
        for key in keys:
            if isinstance(result, dict) and key in result:
                result = result[key]
            else:
                return default
        return result
    
    @staticmethod
    def calculate_cart_total(items: List[Dict]) -> float:
        """Calcule le total d'un panier"""
        total = 0.0
        for item in items:
            price = item.get('price', 0)
            quantity = item.get('quantity', 1)
            total += price * quantity
        return total
    
    @staticmethod
    def group_by(lst: List[Dict], key: str) -> Dict[Any, List[Dict]]:
        """Groupe une liste de dicts par une clé"""
        result = {}
        for item in lst:
            group_key = item.get(key)
            if group_key not in result:
                result[group_key] = []
            result[group_key].append(item)
        return result
    
    @staticmethod
    def debounce(wait_time):
        """Décorateur pour debounce une fonction"""
        def decorator(func):
            from threading import Timer
            timer = None
            
            def debounced(*args, **kwargs):
                nonlocal timer
                if timer is not None:
                    timer.cancel()
                timer = Timer(wait_time, func, args=args, kwargs=kwargs)
                timer.start()
            
            return debounced
        return decorator
