"""
Service de géolocalisation
"""
from kivy.logger import Logger
from plyer import gps
from config.settings import settings


class LocationService:
    """Service pour obtenir la position GPS"""
    
    def __init__(self):
        self.current_latitude = settings.DEFAULT_LATITUDE
        self.current_longitude = settings.DEFAULT_LONGITUDE
        self.is_started = False
        self.on_location = None
    
    def start(self, on_location=None):
        """Démarre le suivi GPS"""
        Logger.info("LocationService: Starting GPS...")
        
        self.on_location = on_location
        
        try:
            gps.configure(
                on_location=self._on_location,
                on_status=self._on_status
            )
            gps.start(minTime=1000, minDistance=0)  # Mise à jour chaque seconde
            self.is_started = True
            
            Logger.info("LocationService: GPS started")
        except Exception as e:
            Logger.error(f"LocationService: Error starting GPS: {e}")
    
    def stop(self):
        """Arrête le suivi GPS"""
        Logger.info("LocationService: Stopping GPS...")
        
        try:
            gps.stop()
            self.is_started = False
            Logger.info("LocationService: GPS stopped")
        except Exception as e:
            Logger.error(f"LocationService: Error stopping GPS: {e}")
    
    def _on_location(self, **kwargs):
        """Callback quand la position change"""
        self.current_latitude = kwargs.get('lat')
        self.current_longitude = kwargs.get('lon')
        
        Logger.info(f"LocationService: Position updated: {self.current_latitude}, {self.current_longitude}")
        
        if self.on_location:
            self.on_location(self.current_latitude, self.current_longitude)
    
    def _on_status(self, stype, status):
        """Callback sur le statut GPS"""
        Logger.info(f"LocationService: Status - {stype}: {status}")
    
    def get_current_location(self):
        """Retourne la position actuelle"""
        return {
            'latitude': self.current_latitude,
            'longitude': self.current_longitude
        }
    
    def request_permissions(self):
        """Demande les permissions de localisation (Android)"""
        try:
            from android.permissions import request_permissions, Permission
            request_permissions([
                Permission.ACCESS_FINE_LOCATION,
                Permission.ACCESS_COARSE_LOCATION
            ])
            Logger.info("LocationService: Permissions requested")
        except Exception as e:
            Logger.warning(f"LocationService: Could not request permissions: {e}")