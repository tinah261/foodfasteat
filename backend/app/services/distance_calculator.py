"""
Service de calcul de distance avec geopy
"""
from typing import Tuple, Dict
from geopy.distance import geodesic
from app.config import settings


class DistanceCalculator:
    """Service pour calculer les distances et les coûts de livraison"""
    
    @staticmethod
    def calculate_distance(
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float
    ) -> float:
        """
        Calcule la distance entre deux points avec geopy
        
        Args:
            lat1, lon1: Coordonnées du point 1
            lat2, lon2: Coordonnées du point 2
            
        Returns:
            Distance en kilomètres
        """
        point1 = (lat1, lon1)
        point2 = (lat2, lon2)
        
        distance = geodesic(point1, point2).kilometers
        
        return round(distance, 2)
    
    @staticmethod
    def calculate_delivery_fee(distance_km: float) -> float:
        """
        Calcule les frais de livraison selon la distance
        
        Formule: BASE_FEE + (distance * FEE_PER_KM)
        
        Args:
            distance_km: Distance en kilomètres
            
        Returns:
            Frais de livraison
        """
        fee = settings.BASE_DELIVERY_FEE + (distance_km * settings.DELIVERY_FEE_PER_KM)
        return round(fee, 2)
    
    @staticmethod
    def calculate_estimated_time(distance_km: float, preparation_time: int = 0) -> int:
        """
        Calcule le temps estimé de livraison
        
        Formule: BASE_TIME + (distance * TIME_PER_KM) + preparation_time
        
        Args:
            distance_km: Distance en kilomètres
            preparation_time: Temps de préparation en minutes
            
        Returns:
            Temps estimé en minutes
        """
        delivery_time = settings.BASE_DELIVERY_TIME_MINUTES + (
            distance_km * settings.TIME_PER_KM_MINUTES
        )
        
        total_time = delivery_time + preparation_time
        
        return int(round(total_time))
    
    @staticmethod
    def calculate_delivery_details(
        restaurant_lat: float,
        restaurant_lon: float,
        delivery_lat: float,
        delivery_lon: float,
        preparation_time: int = 0
    ) -> Dict[str, float]:
        """
        Calcule tous les détails de livraison
        
        Args:
            restaurant_lat, restaurant_lon: Coordonnées du restaurant
            delivery_lat, delivery_lon: Coordonnées de livraison
            preparation_time: Temps de préparation en minutes
            
        Returns:
            Dictionnaire avec distance, frais et temps estimé
        """
        # Calculer la distance
        distance = DistanceCalculator.calculate_distance(
            restaurant_lat,
            restaurant_lon,
            delivery_lat,
            delivery_lon
        )
        
        # Calculer les frais
        delivery_fee = DistanceCalculator.calculate_delivery_fee(distance)
        
        # Calculer le temps
        estimated_time = DistanceCalculator.calculate_estimated_time(
            distance,
            preparation_time
        )
        
        return {
            "distance_km": distance,
            "delivery_fee": delivery_fee,
            "estimated_delivery_time": estimated_time
        }
    
    @staticmethod
    def is_within_delivery_range(
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float,
        max_distance: float = None
    ) -> bool:
        """
        Vérifie si la distance est dans la plage de livraison
        
        Args:
            lat1, lon1: Coordonnées du point 1
            lat2, lon2: Coordonnées du point 2
            max_distance: Distance maximale (utilise settings si None)
            
        Returns:
            True si dans la plage, False sinon
        """
        if max_distance is None:
            max_distance = settings.MAX_DELIVERY_DISTANCE_KM
        
        distance = DistanceCalculator.calculate_distance(lat1, lon1, lat2, lon2)
        
        return distance <= max_distance
    
    @staticmethod
    def find_nearest_point(
        origin_lat: float,
        origin_lon: float,
        points: list[Tuple[float, float, any]]
    ) -> Tuple[float, float, any]:
        """
        Trouve le point le plus proche parmi une liste
        
        Args:
            origin_lat, origin_lon: Coordonnées d'origine
            points: Liste de tuples (lat, lon, data)
            
        Returns:
            Tuple (lat, lon, data) du point le plus proche
        """
        if not points:
            return None
        
        min_distance = float('inf')
        nearest_point = None
        
        for lat, lon, data in points:
            distance = DistanceCalculator.calculate_distance(
                origin_lat,
                origin_lon,
                lat,
                lon
            )
            
            if distance < min_distance:
                min_distance = distance
                nearest_point = (lat, lon, data)
        
        return nearest_point