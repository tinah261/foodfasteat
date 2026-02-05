"""
Client HTTP pour communiquer avec l'API Backend
"""
import requests
import json
from kivy.logger import Logger
from config.settings import settings


class APIClient:
    """Client pour les requêtes HTTP vers l'API"""
    
    def __init__(self):
        self.base_url = settings.API_BASE_URL
        self.timeout = settings.REQUEST_TIMEOUT
        self.token = None
    
    def set_token(self, token):
        """Définit le token d'authentification"""
        self.token = token
    
    def _get_headers(self, extra_headers=None):
        """Construit les headers de la requête"""
        headers = {
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
        
        if self.token:
            headers['Authorization'] = f'Bearer {self.token}'
        
        if extra_headers:
            headers.update(extra_headers)
        
        return headers
    
    def _handle_response(self, response):
        """Gère la réponse HTTP"""
        try:
            # Vérifier le code de statut
            if response.status_code >= 200 and response.status_code < 300:
                # Succès
                try:
                    return True, response.json()
                except json.JSONDecodeError:
                    return True, {'message': 'Success'}
            else:
                # Erreur
                try:
                    error_data = response.json()
                    error_message = error_data.get('detail', 'Une erreur est survenue')
                except:
                    error_message = f'Erreur HTTP {response.status_code}'
                
                Logger.error(f"APIClient: HTTP Error {response.status_code}: {error_message}")
                return False, {'error': error_message}
        
        except Exception as e:
            Logger.error(f"APIClient: Error handling response: {e}")
            return False, {'error': str(e)}
    
    def get(self, endpoint, params=None, success_callback=None, error_callback=None):
        """Requête GET"""
        url = f"{self.base_url}{endpoint}"
        
        Logger.info(f"APIClient: GET {url}")
        
        try:
            response = requests.get(
                url,
                params=params,
                headers=self._get_headers(),
                timeout=self.timeout
            )
            
            success, data = self._handle_response(response)
            
            if success and success_callback:
                success_callback(data)
            elif not success and error_callback:
                error_callback(data.get('error'))
            
            return success, data
        
        except requests.exceptions.Timeout:
            error = "La requête a expiré. Vérifiez votre connexion."
            Logger.error(f"APIClient: Timeout - {error}")
            if error_callback:
                error_callback(error)
            return False, {'error': error}
        
        except requests.exceptions.ConnectionError:
            error = "Impossible de se connecter au serveur. Vérifiez votre connexion."
            Logger.error(f"APIClient: Connection Error - {error}")
            if error_callback:
                error_callback(error)
            return False, {'error': error}
        
        except Exception as e:
            error = f"Erreur: {str(e)}"
            Logger.error(f"APIClient: Exception - {error}")
            if error_callback:
                error_callback(error)
            return False, {'error': error}
    
    def post(self, endpoint, data=None, success_callback=None, error_callback=None):
        """Requête POST"""
        url = f"{self.base_url}{endpoint}"
        
        Logger.info(f"APIClient: POST {url}")
        
        try:
            response = requests.post(
                url,
                json=data,
                headers=self._get_headers(),
                timeout=self.timeout
            )
            
            success, response_data = self._handle_response(response)
            
            if success and success_callback:
                success_callback(response_data)
            elif not success and error_callback:
                error_callback(response_data.get('error'))
            
            return success, response_data
        
        except requests.exceptions.Timeout:
            error = "La requête a expiré."
            if error_callback:
                error_callback(error)
            return False, {'error': error}
        
        except requests.exceptions.ConnectionError:
            error = "Impossible de se connecter au serveur."
            if error_callback:
                error_callback(error)
            return False, {'error': error}
        
        except Exception as e:
            error = str(e)
            if error_callback:
                error_callback(error)
            return False, {'error': error}
    
    def post_form(self, endpoint, data=None, success_callback=None, error_callback=None):
        """Requête POST avec form-urlencoded (pour login)"""
        url = f"{self.base_url}{endpoint}"
        
        Logger.info(f"APIClient: POST (form) {url}")
        
        try:
            headers = self._get_headers()
            headers['Content-Type'] = 'application/x-www-form-urlencoded'
            
            response = requests.post(
                url,
                data=data,  # Pas json, mais data pour form
                headers=headers,
                timeout=self.timeout
            )
            
            success, response_data = self._handle_response(response)
            
            if success and success_callback:
                success_callback(response_data)
            elif not success and error_callback:
                error_callback(response_data.get('error'))
            
            return success, response_data
        
        except Exception as e:
            error = str(e)
            if error_callback:
                error_callback(error)
            return False, {'error': error}
    
    def put(self, endpoint, data=None, success_callback=None, error_callback=None):
        """Requête PUT"""
        url = f"{self.base_url}{endpoint}"
        
        Logger.info(f"APIClient: PUT {url}")
        
        try:
            response = requests.put(
                url,
                json=data,
                headers=self._get_headers(),
                timeout=self.timeout
            )
            
            success, response_data = self._handle_response(response)
            
            if success and success_callback:
                success_callback(response_data)
            elif not success and error_callback:
                error_callback(response_data.get('error'))
            
            return success, response_data
        
        except Exception as e:
            error = str(e)
            if error_callback:
                error_callback(error)
            return False, {'error': error}
    
    def patch(self, endpoint, data=None, success_callback=None, error_callback=None):
        """Requête PATCH"""
        url = f"{self.base_url}{endpoint}"
        
        Logger.info(f"APIClient: PATCH {url}")
        
        try:
            response = requests.patch(
                url,
                json=data,
                headers=self._get_headers(),
                timeout=self.timeout
            )
            
            success, response_data = self._handle_response(response)
            
            if success and success_callback:
                success_callback(response_data)
            elif not success and error_callback:
                error_callback(response_data.get('error'))
            
            return success, response_data
        
        except Exception as e:
            error = str(e)
            if error_callback:
                error_callback(error)
            return False, {'error': error}
    
    def delete(self, endpoint, success_callback=None, error_callback=None):
        """Requête DELETE"""
        url = f"{self.base_url}{endpoint}"
        
        Logger.info(f"APIClient: DELETE {url}")
        
        try:
            response = requests.delete(
                url,
                headers=self._get_headers(),
                timeout=self.timeout
            )
            
            success, response_data = self._handle_response(response)
            
            if success and success_callback:
                success_callback(response_data)
            elif not success and error_callback:
                error_callback(response_data.get('error'))
            
            return success, response_data
        
        except Exception as e:
            error = str(e)
            if error_callback:
                error_callback(error)
            return False, {'error': error}