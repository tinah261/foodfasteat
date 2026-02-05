"""
Composant sidebar (menu latéral)
"""
import streamlit as st
from services.auth import AuthService


def render_sidebar(current_page: str = 'dashboard'):
    """
    Affiche le menu latéral
    
    Args:
        current_page: Page actuellement active
    
    Returns:
        Page sélectionnée
    """
    with st.sidebar:
        # En-tête
        st.markdown("### Food Delivery Admin")
        st.markdown("---")
        
        # Informations utilisateur
        user = AuthService.get_current_user()
        st.markdown(f"**Utilisateur:** {user.get('full_name', 'Admin')}")
        st.caption(f"Email: {user.get('email', '')}")
        st.caption(f"Role: {user.get('role', 'admin').capitalize()}")
        st.markdown("---")
        
        # Menu de navigation
        st.markdown("### Menu Navigation")
        
        pages = {
            'Dashboard': 'dashboard',
            'Restaurants': 'restaurants',
            'Commandes': 'orders',
            'Utilisateurs': 'users',
            'Livreurs': 'couriers',
            'Menu Items': 'menu_items',
            'Statistiques': 'analytics',
            'Paramètres': 'settings'
        }
        
        selected_page = current_page
        
        for page_name, page_key in pages.items():
            if st.button(
                page_name,
                key=f"nav_{page_key}",
                use_container_width=True,
                type="primary" if current_page == page_key else "secondary"
            ):
                selected_page = page_key
        
        st.markdown("---")
        
        # Section aide
        with st.expander("Aide & Support"):
            st.markdown("""
            **Documentation**
            - Guide utilisateur
            - API Reference
            
            **Contact**
            - Email: support@fooddelivery.com
            - Tel: +261 XX XXX XXXX
            """)
        
        st.markdown("---")
        
        # Déconnexion
        if st.button("Deconnexion", use_container_width=True, type="secondary"):
            AuthService.logout()
            st.rerun()
    
    return selected_page