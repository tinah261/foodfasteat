"""
Client API pour communiquer avec le backend
"""
import requests
import streamlit as st
from typing import Optional, Dict, Any
from config.settings import API_BASE_URL


class APIClient:
    """Client pour communiquer avec l'API backend"""
    
    def __init__(self):
        self.base_url = API_BASE_URL
        self.timeout = 30
    
    def _get_headers(self) -> dict:
        """Récupère les headers avec le token"""
        headers = {'Content-Type': 'application/json'}
        
        token = st.session_state.get('token')
        if token:
            headers['Authorization'] = f'Bearer {token}'
        
        return headers
    
    def login(self, username: str, password: str) -> Optional[dict]:
        """Connexion"""
        try:
            response = requests.post(
                f'{self.base_url}/api/auth/login',
                data={'username': username, 'password': password},
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            st.error(f"Erreur de connexion : {e}")
            return None
    
    def get(self, endpoint: str, params: Optional[dict] = None) -> Optional[dict]:
        """Requête GET"""
        try:
            response = requests.get(
                f'{self.base_url}{endpoint}',
                headers=self._get_headers(),
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            st.error(f"Erreur GET {endpoint}: {e}")
            return None
    
    def post(self, endpoint: str, data: dict) -> Optional[dict]:
        """Requête POST"""
        try:
            response = requests.post(
                f'{self.base_url}{endpoint}',
                headers=self._get_headers(),
                json=data,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            st.error(f"Erreur POST {endpoint}: {e}")
            return None
        
    
    
    def patch(self, endpoint: str, data: dict) -> Optional[dict]:
        """Requête PATCH"""
        try:
            response = requests.patch(
                f'{self.base_url}{endpoint}',
                headers=self._get_headers(),
                json=data,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            st.error(f"Erreur PATCH {endpoint}: {e}")
            return None
    
    def delete(self, endpoint: str) -> bool:
        """Requête DELETE"""
        try:
            response = requests.delete(
                f'{self.base_url}{endpoint}',
                headers=self._get_headers(),
                timeout=self.timeout
            )
            response.raise_for_status()
            return True
        except Exception as e:
            st.error(f"Erreur DELETE {endpoint}: {e}")
            return False