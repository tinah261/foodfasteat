"""
Application Web Admin - Food Delivery
Version complète avec toutes les pages
"""
import streamlit as st
from services.auth import AuthService
from config.settings import APP_TITLE, APP_ICON

# Import des pages
from pages.dashboard import render_dashboard
from pages.restaurants import render_restaurants
from pages.orders import render_orders
from pages.users import render_users
from pages.couriers import render_couriers
from pages.menu_items import render_menu_items
from pages.analytics import render_analytics

# Configuration de la page
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #2E86C1;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .login-container {
        max-width: 400px;
        margin: 0 auto;
        padding: 2rem;
        background: white;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    /* Style pour les boutons du menu */
    .stButton>button {
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateX(5px);
    }
    /* Style pour les métriques */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
    }
</style>
""", unsafe_allow_html=True)


def login_page():
    """Page de connexion"""
    st.markdown(f'<h1 class="main-header">{APP_TITLE}</h1>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<div class="login-container">', unsafe_allow_html=True)
        
        st.markdown("### Connexion Administrateur")
        
        with st.form("login_form"):
            username = st.text_input("Nom d'utilisateur", placeholder="admin")
            password = st.text_input("Mot de passe", type="password", placeholder="••••••••")
            
            submit = st.form_submit_button("Se connecter", use_container_width=True)
            
            if submit:
                if username and password:
                    with st.spinner("Connexion en cours..."):
                        result = AuthService.login(username, password)
                    
                    if result['success']:
                        st.success("Connexion reussie!")
                        st.rerun()
                    else:
                        st.error(f"Erreur: {result.get('error', 'Erreur de connexion')}")
                else:
                    st.warning("Veuillez remplir tous les champs")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Infos de démo
        with st.expander("Identifiants de demo"):
            st.code("""
Username: admin
Password: admin123
            """)


def main_app():
    """Application principale"""
    # Sidebar
    with st.sidebar:
        st.markdown(f"### {APP_TITLE}")
        st.markdown("---")
        
        user = AuthService.get_current_user()
        st.markdown(f"**Utilisateur:** {user.get('full_name', 'Admin')}")
        st.caption(f"Email: {user.get('email', '')}")
        st.caption(f"Role: {user.get('role', 'admin').capitalize()}")
        st.markdown("---")
        
        # Menu
        st.markdown("### Menu Navigation")
        
        pages = {
            "Dashboard": "dashboard",
            "Restaurants": "restaurants",
            "Commandes": "orders",
            "Utilisateurs": "users",
            "Livreurs": "couriers",
            "Menu Items": "menu_items",
            "Avis": "ratings", 
            "Analytics": "analytics"
        }
        
        # Sélection de page
        if 'current_page' not in st.session_state:
            st.session_state.current_page = 'dashboard'
        
        for page_name, page_key in pages.items():
            button_type = "primary" if st.session_state.current_page == page_key else "secondary"
            
            if st.button(page_name, key=f"nav_{page_key}", use_container_width=True, type=button_type):
                st.session_state.current_page = page_key
                st.rerun()
        
        st.markdown("---")
        
        # Informations système
        with st.expander("Informations systeme"):
            st.caption("Version: 1.0.0")
            st.caption("API: http://localhost:8000")
            
            # Test de connexion API
            if st.button("Tester la connexion API", use_container_width=True):
                from services.api_client import APIClient
                client = APIClient()
                
                try:
                    import requests
                    response = requests.get(f"{client.base_url}/health", timeout=5)
                    
                    if response.status_code == 200:
                        st.success("API accessible")
                    else:
                        st.error(f"API erreur: {response.status_code}")
                except Exception as e:
                    st.error(f"API non accessible: {str(e)}")
        
        st.markdown("---")
        
        # Déconnexion
        if st.button("Deconnexion", use_container_width=True, type="secondary"):
            if st.session_state.get('confirm_logout'):
                AuthService.logout()
                st.rerun()
            else:
                st.session_state.confirm_logout = True
                st.warning("Cliquez a nouveau pour confirmer")
    
    # Réinitialiser la confirmation de déconnexion si on navigue
    if st.session_state.get('confirm_logout') and st.session_state.get('last_page') != st.session_state.current_page:
        st.session_state.confirm_logout = False
    
    st.session_state.last_page = st.session_state.current_page
    
    # Contenu principal
    page = st.session_state.current_page
    
    try:
        if page == 'dashboard':
            render_dashboard()
        elif page == 'restaurants':
            render_restaurants()
        elif page == 'orders':
            render_orders()
        elif page == 'users':
            render_users()
        elif page == 'couriers':
            render_couriers()
        elif page == 'menu_items':
            render_menu_items()
        elif page == 'analytics':
            render_analytics()
    except Exception as e:
        st.error(f"Erreur lors du chargement de la page: {str(e)}")
        
        with st.expander("Details de l'erreur"):
            st.code(str(e))
        
        if st.button("Retour au Dashboard"):
            st.session_state.current_page = 'dashboard'
            st.rerun()


# Point d'entrée
if __name__ == "__main__":
    # Initialiser les variables de session
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    if 'user' not in st.session_state:
        st.session_state.user = None
    
    if 'token' not in st.session_state:
        st.session_state.token = None
    
    # Vérifier l'authentification
    if not AuthService.is_authenticated():
        login_page()
    else:
        main_app()
