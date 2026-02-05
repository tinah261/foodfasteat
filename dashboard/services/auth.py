"""
Service d'authentification
"""
import streamlit as st
from services.api_client import APIClient


class AuthService:
    """Gestion de l'authentification"""
    
    @staticmethod
    def login(username: str, password: str) -> dict:
        """Connexion utilisateur"""
        client = APIClient()
        
        try:
            # ⚠️ MODIFICATION: Login avec form-urlencoded
            import requests
            
            response = requests.post(
                f'{client.base_url}/api/auth/login',
                data={'username': username, 'password': password},  # ✅ Form data, pas JSON
                timeout=client.timeout
            )
            response.raise_for_status()
            result = response.json()
            
            if result:
                # Stocker dans la session
                st.session_state.authenticated = True
                st.session_state.user = result['user']
                st.session_state.token = result['access_token']
                
                return {'success': True, 'user': result['user']}
            else:
                return {'success': False, 'error': 'Identifiants incorrects'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def register(user_data: dict) -> dict:
        """Inscription d'un utilisateur"""
        client = APIClient()
        
        try:
            # ✅ NOUVEAU: Méthode d'inscription
            response = client.post('/api/auth/register', user_data)
            
            if response:
                return {'success': True, 'user': response}
            else:
                return {'success': False, 'error': 'Erreur lors de l\'inscription'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def logout():
        """Déconnexion"""
        # ✅ NOUVEAU: Appeler l'endpoint logout
        client = APIClient()
        client.post('/api/auth/logout', {})
        
        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.token = None
    
    @staticmethod
    def is_authenticated() -> bool:
        """Vérifie si l'utilisateur est connecté"""
        return st.session_state.get('authenticated', False)
    
    @staticmethod
    def get_current_user() -> dict:
        """Récupère l'utilisateur connecté"""
        return st.session_state.get('user', {})
    
    @staticmethod
    def require_auth():
        """Décorateur pour protéger les pages"""
        if not AuthService.is_authenticated():
            st.warning("Veuillez vous connecter pour accéder à cette page")
            st.stop()