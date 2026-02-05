"""
Page Utilisateurs - Gestion des utilisateurs
"""
import streamlit as st
import pandas as pd
from services.api_client import APIClient
from utils.helpers import format_datetime, format_phone


def render_users():
    """Affiche la page de gestion des utilisateurs"""
    st.title("Gestion des Utilisateurs")
    
    client = APIClient()
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["Liste des utilisateurs", "Ajouter un utilisateur", "Statistiques"])
    
    with tab1:
        render_users_list(client)
    
    with tab2:
        render_add_user(client)
    
    with tab3:
        render_users_stats(client)


def render_users_list(client):
    """Affiche la liste des utilisateurs"""
    st.subheader("Liste des utilisateurs")
    
    # Filtres
    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
    
    with col1:
        search_query = st.text_input("Rechercher", placeholder="Nom, email, username...")
    
    with col2:
        filter_role = st.selectbox(
            "Filtrer par role",
            ["Tous", "Admin", "Client", "Restaurant", "Livreur"]
        )
    
    with col3:
        filter_active = st.selectbox(
            "Filtrer par statut",
            ["Tous", "Actifs", "Inactifs"]
        )
    
    with col4:
        if st.button("Rafraichir", use_container_width=True):
            st.rerun()
    
    # Récupérer les données
    with st.spinner("Chargement des utilisateurs..."):
        params = {'limit': 200}
        
        role_map = {
            "Admin": "admin",
            "Client": "client",
            "Restaurant": "restaurant",
            "Livreur": "courier"
        }
        
        if filter_role != "Tous":
            params['role'] = role_map.get(filter_role)
        
        response = client.get('/api/users', params={'skip': 0, 'limit': 100})
    
    if not response:
        st.error("Impossible de charger les utilisateurs")
        return
    
    users = response
    
    # Filtrer par recherche
    if search_query:
        search_lower = search_query.lower()
        users = [
            u for u in users
            if search_lower in u.get('full_name', '').lower()
            or search_lower in u.get('email', '').lower()
            or search_lower in u.get('username', '').lower()
        ]
    
    # Filtrer par statut actif
    if filter_active == "Actifs":
        users = [u for u in users if u.get('is_active', False)]
    elif filter_active == "Inactifs":
        users = [u for u in users if not u.get('is_active', False)]
    
    # Affichage
    st.caption(f"Total: {len(users)} utilisateur(s)")
    
    if not users:
        st.info("Aucun utilisateur trouve")
        return
    
    # Pagination
    items_per_page = 15
    total_pages = (len(users) - 1) // items_per_page + 1
    
    if 'users_page' not in st.session_state:
        st.session_state.users_page = 0
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("< Precedent") and st.session_state.users_page > 0:
            st.session_state.users_page -= 1
    
    with col2:
        st.markdown(f"<div style='text-align: center;'>Page {st.session_state.users_page + 1} / {total_pages}</div>", unsafe_allow_html=True)
    
    with col3:
        if st.button("Suivant >") and st.session_state.users_page < total_pages - 1:
            st.session_state.users_page += 1
    
    # Utilisateurs de la page actuelle
    start_idx = st.session_state.users_page * items_per_page
    end_idx = start_idx + items_per_page
    page_users = users[start_idx:end_idx]
    
    # Afficher les utilisateurs
    for user in page_users:
        is_active = user.get('is_active', False)
        role = user.get('role', 'unknown').capitalize()
        
        role_colors = {
            'Admin': '#E74C3C',
            'Client': '#3498DB',
            'Restaurant': '#F39C12',
            'Courier': '#9B59B6'
        }
        
        role_color = role_colors.get(role, '#95A5A6')
        
        with st.expander(f"{user.get('full_name', 'Unknown')} - {role}"):
            col1, col2, col3 = st.columns([2, 2, 1])
            
            with col1:
                st.markdown(f"**ID:** {user.get('id')}")
                st.markdown(f"**Nom complet:** {user.get('full_name', 'N/A')}")
                st.markdown(f"**Username:** {user.get('username', 'N/A')}")
                st.markdown(f"**Email:** {user.get('email', 'N/A')}")
                st.markdown(f"**Telephone:** {format_phone(user.get('phone', 'N/A'))}")
            
            with col2:
                st.markdown(f"**Role:** <span style='color: {role_color}; font-weight: bold;'>{role}</span>", unsafe_allow_html=True)
                
                status_color = "green" if is_active else "red"
                status_text = "Actif" if is_active else "Inactif"
                st.markdown(f"**Statut:** :{status_color}[{status_text}]")
                
                st.markdown(f"**Date creation:** {format_datetime(user.get('created_at', ''))}")
                st.markdown(f"**Derniere mise a jour:** {format_datetime(user.get('updated_at', ''))}")
            
            with col3:
                st.markdown("**Actions:**")
                
                # Toggle statut actif
                toggle_text = "Desactiver" if is_active else "Activer"
                
                if st.button(toggle_text, key=f"toggle_user_{user.get('id')}", use_container_width=True):
                    new_status = not is_active
                    result = client.patch(
                        f"/api/auth/users/{user.get('id')}",
                        {'is_active': new_status}
                    )
                    
                    if result:
                        st.success(f"Utilisateur {toggle_text.lower()}")
                        st.rerun()
                    else:
                        st.error("Erreur lors de la mise a jour")
                
                # Modifier
                if st.button("Modifier", key=f"edit_user_{user.get('id')}", use_container_width=True):
                    st.session_state.edit_user = user
                    st.session_state.show_edit_user_dialog = True
                
                # Supprimer
                if st.button("Supprimer", key=f"delete_user_{user.get('id')}", use_container_width=True, type="secondary"):
                    if st.session_state.get(f"confirm_delete_user_{user.get('id')}"):
                        result = client.delete(f"/api/auth/users/{user.get('id')}")
                        
                        if result:
                            st.success("Utilisateur supprime")
                            st.rerun()
                        else:
                            st.error("Erreur lors de la suppression")
                    else:
                        st.session_state[f"confirm_delete_user_{user.get('id')}"] = True
                        st.warning("Cliquez a nouveau pour confirmer")


def render_add_user(client):
    """Formulaire d'ajout d'utilisateur"""
    st.subheader("Ajouter un nouvel utilisateur")
    
    with st.form("add_user_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            full_name = st.text_input("Nom complet *", placeholder="John Doe")
            username = st.text_input("Username *", placeholder="johndoe")
            email = st.text_input("Email *", placeholder="john@example.com")
            phone = st.text_input("Telephone *", placeholder="+261 XX XXX XXXX")
        
        with col2:
            password = st.text_input("Mot de passe *", type="password", placeholder="Minimum 8 caracteres")
            confirm_password = st.text_input("Confirmer le mot de passe *", type="password")
            
            role = st.selectbox(
                "Role *",
                ["client", "restaurant", "courier", "admin"]
            )
            
            is_active = st.checkbox("Actif", value=True)
        
        submitted = st.form_submit_button("Ajouter l'utilisateur", use_container_width=True)
        
        if submitted:
            # Validation
            errors = []
            
            if not all([full_name, username, email, phone, password, confirm_password]):
                errors.append("Veuillez remplir tous les champs obligatoires")
            
            if password != confirm_password:
                errors.append("Les mots de passe ne correspondent pas")
            
            if len(password) < 8:
                errors.append("Le mot de passe doit contenir au moins 8 caracteres")
            
            if errors:
                for error in errors:
                    st.error(error)
            else:
                data = {
                    'full_name': full_name,
                    'username': username,
                    'email': email,
                    'phone': phone,
                    'password': password,
                    'role': role,
                    'is_active': is_active
                }
                
                result = client.post('/api/auth/register', data)
                
                if result:
                    st.success(f"Utilisateur '{full_name}' ajoute avec succes!")
                    st.balloons()
                else:
                    st.error("Erreur lors de l'ajout de l'utilisateur")


def render_users_stats(client):
    """Affiche les statistiques des utilisateurs"""
    st.subheader("Statistiques des utilisateurs")
    
    with st.spinner("Chargement des statistiques..."):
        response = client.get('/api/users', {'limit': 1000})
    
    if not response:
        st.error("Impossible de charger les donnees")
        return
    
    users = response
    
    # Métriques
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total utilisateurs", len(users))
    
    with col2:
        active_count = sum(1 for u in users if u.get('is_active'))
        st.metric("Actifs", active_count)
    
    with col3:
        clients = sum(1 for u in users if u.get('role') == 'client')
        st.metric("Clients", clients)
    
    with col4:
        restaurants = sum(1 for u in users if u.get('role') == 'restaurant')
        st.metric("Restaurants", restaurants)
    
    st.markdown("---")
    
    # Graphiques
    from components.charts import render_pie_chart, render_bar_chart
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Repartition par role")
        
        role_counts = {}
        role_labels = {
            'admin': 'Administrateur',
            'client': 'Client',
            'restaurant': 'Restaurant',
            'courier': 'Livreur'
        }
        
        for user in users:
            role = user.get('role', 'unknown')
            label = role_labels.get(role, role.capitalize())
            role_counts[label] = role_counts.get(label, 0) + 1
        
        df = pd.DataFrame([
            {'Role': k, 'Nombre': v}
            for k, v in role_counts.items()
        ])
        
        render_pie_chart(df, 'Role', 'Nombre', 'Repartition par role')
    
    with col2:
        st.subheader("Utilisateurs actifs vs inactifs")
        
        status_counts = {
            'Actifs': sum(1 for u in users if u.get('is_active')),
            'Inactifs': sum(1 for u in users if not u.get('is_active'))
        }
        
        df = pd.DataFrame([
            {'Statut': k, 'Nombre': v}
            for k, v in status_counts.items()
        ])
        
        render_pie_chart(df, 'Statut', 'Nombre', 'Statut des utilisateurs')