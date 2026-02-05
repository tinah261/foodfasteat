"""
Page Restaurants - Gestion des restaurants (VERSION AVEC ADMIN)
Permet à l'admin de créer des restaurants pour n'importe quel utilisateur
"""
import streamlit as st
import pandas as pd
from services.api_client import APIClient
from utils.helpers import format_currency, format_datetime, format_distance, format_phone


def render_restaurants():
    """Affiche la page de gestion des restaurants"""
    st.title("🍴 Gestion des Restaurants")
    
    # Initialiser le client API
    try:
        client = APIClient()
    except Exception as e:
        st.error(f"❌ Erreur d'initialisation de l'API: {e}")
        return
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📋 Liste des restaurants", "➕ Ajouter un restaurant", "📊 Statistiques"])
    
    with tab1:
        render_restaurants_list(client)
    
    with tab2:
        render_add_restaurant(client)
    
    with tab3:
        render_restaurants_stats(client)


def render_restaurants_list(client):
    """Affiche la liste des restaurants"""
    st.subheader("Liste des restaurants")
    
    # Initialiser les clés de session_state
    if 'selected_restaurant_menu' not in st.session_state:
        st.session_state.selected_restaurant_menu = None
    
    if 'selected_restaurant_orders' not in st.session_state:
        st.session_state.selected_restaurant_orders = None
    
    if 'confirm_delete' not in st.session_state:
        st.session_state.confirm_delete = {}
    
    # Filtres
    col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
    
    with col1:
        search_query = st.text_input(
            "🔍 Rechercher", 
            placeholder="Nom, ville, type de cuisine...", 
            key="search_restaurant"
        )
    
    with col2:
        filter_city = st.text_input("Ville", placeholder="Antananarivo", key="filter_city")
    
    with col3:
        filter_status = st.selectbox(
            "Statut",
            ["Tous", "Ouverts", "Fermés"],
            key="filter_status"
        )
    
    with col4:
        if st.button("🔄 Rafraîchir", use_container_width=True):
            st.session_state.selected_restaurant_menu = None
            st.session_state.selected_restaurant_orders = None
            st.rerun()
    
    # Récupérer les données
    with st.spinner("Chargement des restaurants..."):
        params = {'skip': 0, 'limit': 1000}
        
        if filter_city:
            params['city'] = filter_city
        
        if filter_status == "Ouverts":
            params['is_open'] = 'true'
        elif filter_status == "Fermés":
            params['is_open'] = 'false'
        
        try:
            response = client.get('/api/restaurants/', params)
        except Exception as e:
            st.error(f"❌ Erreur lors du chargement des restaurants: {e}")
            return
    
    if response is None:
        st.error("❌ Impossible de charger les restaurants (réponse vide)")
        return
    
    # Gérer les différents formats de réponse
    if isinstance(response, dict):
        restaurants = response.get('items', [])
        total = response.get('total', len(restaurants))
    elif isinstance(response, list):
        restaurants = response
        total = len(restaurants)
    else:
        st.error(f"❌ Format de réponse inattendu: {type(response)}")
        return
    
    # Filtrer par recherche
    if search_query and restaurants:
        search_lower = search_query.lower()
        restaurants = [
            r for r in restaurants
            if search_lower in str(r.get('name', '')).lower()
            or search_lower in str(r.get('city', '')).lower()
            or search_lower in str(r.get('cuisine_type', '')).lower()
        ]
    
    # Affichage du total
    st.caption(f"Total: {total} restaurant(s) | Affichés: {len(restaurants)}")
    
    if not restaurants:
        st.info("ℹ️ Aucun restaurant trouvé")
        return
    
    # Récupérer les commandes
    try:
        orders_response = client.get('/api/orders/', params={'skip': 0, 'limit': 1000})
        
        if isinstance(orders_response, dict):
            orders = orders_response.get('items', [])
        elif isinstance(orders_response, list):
            orders = orders_response
        else:
            orders = []
    except Exception as e:
        st.warning(f"⚠️ Impossible de charger les commandes: {e}")
        orders = []
    
    # Afficher les restaurants
    for restaurant in restaurants:
        restaurant_id = restaurant.get('id')
        
        if not restaurant_id:
            st.warning("⚠️ Restaurant sans ID détecté (données invalides)")
            continue
        
        is_open = restaurant.get('is_open', False)
        avg_rating = restaurant.get('average_rating', 0) or 0
        total_ratings = restaurant.get('total_ratings', 0) or 0
        
        status_badge = "🟢 Ouvert" if is_open else "🔴 Fermé"
        status_color = "green" if is_open else "red"
        
        # Calculer le nombre de commandes
        restaurant_orders = [o for o in orders if o.get('restaurant_id') == restaurant_id]
        total_orders = len(restaurant_orders)
        active_orders = sum(1 for o in restaurant_orders if o.get('status') not in ['delivered', 'cancelled'])
        
        with st.expander(f"{restaurant.get('name', 'N/A')} - {status_badge}", expanded=False):
            col1, col2, col3 = st.columns([2, 2, 1])
            
            with col1:
                st.markdown("### 🏪 Informations générales")
                st.markdown(f"**ID:** {restaurant_id}")
                st.markdown(f"**Nom:** {restaurant.get('name', 'N/A')}")
                st.markdown(f"**Type de cuisine:** {restaurant.get('cuisine_type', 'N/A')}")
                st.markdown(f"**📍 Adresse:** {restaurant.get('address', 'N/A')}")
                st.markdown(f"**Ville:** {restaurant.get('city', 'N/A')} {restaurant.get('postal_code', '')}")
                st.markdown(f"**📞 Téléphone:** {format_phone(restaurant.get('phone', 'N/A'))}")
                st.markdown(f"**📧 Email:** {restaurant.get('email', 'N/A')}")
            
            with col2:
                st.markdown("### 📊 Performance")
                st.markdown(f"**Note moyenne:** ⭐ {avg_rating:.1f}/5 ({total_ratings} avis)")
                st.markdown(f"**Commandes totales:** {total_orders}")
                st.markdown(f"**Commandes actives:** {active_orders}")
                
                delivered = sum(1 for o in restaurant_orders if o.get('status') == 'delivered')
                revenue = sum(o.get('total_price', 0) or 0 for o in restaurant_orders if o.get('status') == 'delivered')
                
                st.markdown(f"**Commandes livrées:** {delivered}")
                st.markdown(f"**Revenus totaux:** {format_currency(revenue)}")
                
                st.markdown("### 💰 Tarifs")
                st.markdown(f"**Frais de livraison:** {format_currency(restaurant.get('delivery_fee', 0) or 0)}")
                st.markdown(f"**Commande minimum:** {format_currency(restaurant.get('minimum_order', 0) or 0)}")
                st.markdown(f"**Temps de livraison:** ~{restaurant.get('average_delivery_time', 0) or 0} min")
                
                st.markdown(f"**Statut:** :{status_color}[{status_badge}]")
            
            with col3:
                st.markdown("### ⚙️ Actions")
                
                # Toggle statut ouvert/fermé
                toggle_text = "🔴 Fermer" if is_open else "🟢 Ouvrir"
                
                if st.button(
                    toggle_text,
                    key=f"toggle_restaurant_{restaurant_id}",
                    use_container_width=True
                ):
                    with st.spinner("Mise à jour..."):
                        try:
                            result = client.patch(f"/api/restaurants/{restaurant_id}/toggle-status")
                            
                            if result:
                                st.success("✅ Statut mis à jour")
                                st.rerun()
                            else:
                                st.error("❌ Erreur lors de la mise à jour")
                        except Exception as e:
                            st.error(f"❌ Erreur: {e}")
                
                # Voir le menu
                if st.button(
                    "📋 Voir le menu",
                    key=f"view_menu_{restaurant_id}",
                    use_container_width=True
                ):
                    st.session_state.selected_restaurant_menu = restaurant_id
                    st.rerun()
                
                # Voir les commandes
                if st.button(
                    "📦 Voir les commandes",
                    key=f"view_orders_{restaurant_id}",
                    use_container_width=True
                ):
                    st.session_state.selected_restaurant_orders = restaurant_id
                    st.rerun()
                
                # Modifier
                if st.button(
                    "✏️ Modifier",
                    key=f"edit_restaurant_{restaurant_id}",
                    use_container_width=True,
                    type="primary"
                ):
                    st.info("💡 La fonction de modification sera disponible prochainement")
                
                # Supprimer
                confirm_key = f"confirm_delete_restaurant_{restaurant_id}"
                
                if st.button(
                    "🗑️ Supprimer",
                    key=f"delete_restaurant_{restaurant_id}",
                    use_container_width=True,
                    type="secondary"
                ):
                    if st.session_state.confirm_delete.get(confirm_key):
                        with st.spinner("Suppression..."):
                            try:
                                result = client.delete(f"/api/restaurants/{restaurant_id}")
                                
                                if result:
                                    st.success("✅ Restaurant supprimé")
                                    st.session_state.confirm_delete[confirm_key] = False
                                    st.rerun()
                                else:
                                    st.error("❌ Erreur lors de la suppression")
                            except Exception as e:
                                st.error(f"❌ Erreur: {e}")
                    else:
                        st.session_state.confirm_delete[confirm_key] = True
                        st.warning("⚠️ Cliquez à nouveau pour confirmer")
            
            # Informations complémentaires
            st.markdown("---")
            st.markdown("### ℹ️ Informations complémentaires")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**📍 Localisation:**")
                lat = restaurant.get('latitude')
                lon = restaurant.get('longitude')
                
                if lat is not None and lon is not None:
                    st.markdown(f"- Latitude: {lat:.6f}")
                    st.markdown(f"- Longitude: {lon:.6f}")
                    
                    try:
                        map_data = pd.DataFrame({
                            'lat': [float(lat)],
                            'lon': [float(lon)]
                        })
                        st.map(map_data, zoom=13)
                    except Exception as e:
                        st.error(f"❌ Erreur d'affichage de la carte: {e}")
                else:
                    st.markdown("- Coordonnées GPS non disponibles")
            
            with col2:
                st.markdown("**📅 Dates:**")
                created_at = restaurant.get('created_at')
                if created_at:
                    st.markdown(f"- Création: {format_datetime(created_at)}")
                
                updated_at = restaurant.get('updated_at')
                if updated_at:
                    st.markdown(f"- Dernière mise à jour: {format_datetime(updated_at)}")
                
                st.markdown("**👤 Propriétaire:**")
                owner_id = restaurant.get('owner_id', 'N/A')
                st.markdown(f"- ID Propriétaire: {owner_id}")
        
        # Afficher le menu HORS de l'expander
        if st.session_state.selected_restaurant_menu == restaurant_id:
            st.markdown("---")
            st.markdown(f"### 📋 Menu de {restaurant.get('name', 'N/A')}")
            
            with st.spinner("Chargement du menu..."):
                try:
                    menu_response = client.get(
                        f'/api/menu/restaurants/{restaurant_id}/menu',
                        params={'skip': 0, 'limit': 100}
                    )
                    
                    if isinstance(menu_response, dict):
                        menu_items = menu_response.get('items', [])
                    elif isinstance(menu_response, list):
                        menu_items = menu_response
                    else:
                        menu_items = []
                    
                    if menu_items:
                        df_menu = pd.DataFrame([
                            {
                                'ID': item.get('id', 'N/A'),
                                'Nom': item.get('name', 'N/A'),
                                'Catégorie': item.get('category', 'N/A'),
                                'Prix': format_currency(item.get('price', 0) or 0),
                                'Disponible': '✅ Oui' if item.get('is_available') else '❌ Non',
                                'Commandes': item.get('order_count', 0) or 0,
                                'Temps prep': f"{item.get('preparation_time', 0) or 0} min"
                            }
                            for item in menu_items
                        ])
                        
                        st.dataframe(df_menu, use_container_width=True, hide_index=True)
                    else:
                        st.info("ℹ️ Aucun item au menu")
                
                except Exception as e:
                    st.error(f"❌ Erreur lors du chargement du menu: {e}")
            
            if st.button("❌ Fermer le menu", key=f"close_menu_{restaurant_id}"):
                st.session_state.selected_restaurant_menu = None
                st.rerun()
            
            st.markdown("---")
        
        # Afficher les commandes HORS de l'expander
        if st.session_state.selected_restaurant_orders == restaurant_id:
            st.markdown("---")
            st.markdown(f"### 📦 Commandes de {restaurant.get('name', 'N/A')}")
            
            if restaurant_orders:
                restaurant_orders_sorted = sorted(
                    restaurant_orders,
                    key=lambda x: x.get('created_at', ''),
                    reverse=True
                )[:20]
                
                df_orders = pd.DataFrame([
                    {
                        'ID': o.get('id', 'N/A'),
                        'N°': o.get('order_number', 'N/A'),
                        'Date': format_datetime(o.get('created_at', '')),
                        'Statut': o.get('status', 'N/A').replace('_', ' ').title(),
                        'Items': len(o.get('items', [])),
                        'Total': format_currency(o.get('total_price', 0) or 0),
                        'Paiement': o.get('payment_method', 'N/A').upper()
                    }
                    for o in restaurant_orders_sorted
                ])
                
                st.dataframe(df_orders, use_container_width=True, hide_index=True)
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Total commandes", len(restaurant_orders))
                
                with col2:
                    delivered_count = sum(1 for o in restaurant_orders if o.get('status') == 'delivered')
                    st.metric("Livrées", delivered_count)
                
                with col3:
                    active_count = sum(1 for o in restaurant_orders if o.get('status') not in ['delivered', 'cancelled'])
                    st.metric("En cours", active_count)
                
                with col4:
                    cancelled_count = sum(1 for o in restaurant_orders if o.get('status') == 'cancelled')
                    st.metric("Annulées", cancelled_count)
            else:
                st.info("ℹ️ Aucune commande trouvée pour ce restaurant")
            
            if st.button("❌ Fermer les commandes", key=f"close_orders_{restaurant_id}"):
                st.session_state.selected_restaurant_orders = None
                st.rerun()
            
            st.markdown("---")


def render_add_restaurant(client):
    """Formulaire d'ajout de restaurant - VERSION ADMIN"""
    st.subheader("➕ Ajouter un nouveau restaurant")
    
    # 🔥 NOUVEAU: Vérifier si l'utilisateur est admin
    try:
        current_user = client.get('/api/auth/me')
        is_admin = current_user and current_user.get('role') == 'admin'
    except:
        is_admin = False
    
    if is_admin:
        st.success("✅ Mode Administrateur - Vous pouvez créer un restaurant pour n'importe quel utilisateur")
        
        # 🔥 NOUVEAU: Section pour choisir le propriétaire
        st.markdown("### 👤 Propriétaire du restaurant")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Charger la liste des utilisateurs avec rôle 'restaurant'
            with st.spinner("Chargement des utilisateurs..."):
                try:
                    users_response = client.get('/api/users/', params={'skip': 0, 'limit': 1000})
                    
                    if isinstance(users_response, dict):
                        all_users = users_response.get('items', [])
                    elif isinstance(users_response, list):
                        all_users = users_response
                    else:
                        all_users = []
                    
                    # Filtrer uniquement les utilisateurs avec rôle 'restaurant'
                    restaurant_users = [u for u in all_users if u.get('role') == 'restaurant']
                    
                except Exception as e:
                    st.error(f"❌ Erreur lors du chargement des utilisateurs: {e}")
                    restaurant_users = []
        
        with col2:
            create_mode = st.radio(
                "Mode de création",
                ["Utilisateur existant", "Nouvel utilisateur"],
                help="Choisissez si vous voulez créer un restaurant pour un utilisateur existant ou créer un nouvel utilisateur"
            )
        
        owner_id = None
        new_user_data = None
        
        if create_mode == "Utilisateur existant":
            if restaurant_users:
                # Créer un dictionnaire pour l'affichage
                user_options = {
                    f"{u.get('username')} ({u.get('full_name', 'N/A')}) - ID: {u.get('id')}": u.get('id')
                    for u in restaurant_users
                }
                
                selected_user = st.selectbox(
                    "Sélectionner le propriétaire du restaurant",
                    options=list(user_options.keys()),
                    help="Choisissez l'utilisateur qui sera propriétaire de ce restaurant"
                )
                
                owner_id = user_options[selected_user]
                
                st.info(f"🆔 ID du propriétaire sélectionné: {owner_id}")
            else:
                st.warning("⚠️ Aucun utilisateur avec le rôle 'restaurant' trouvé. Créez d'abord un utilisateur ou utilisez le mode 'Nouvel utilisateur'.")
        
        else:  # Nouvel utilisateur
            st.markdown("#### 🆕 Informations du nouvel utilisateur")
            
            col1, col2 = st.columns(2)
            
            with col1:
                new_username = st.text_input("Nom d'utilisateur *", placeholder="restaurant_user", key="new_username")
                new_email = st.text_input("Email *", placeholder="user@restaurant.com", key="new_email")
                new_full_name = st.text_input("Nom complet *", placeholder="John Doe", key="new_full_name")
            
            with col2:
                new_password = st.text_input("Mot de passe *", type="password", placeholder="Minimum 8 caractères", key="new_password")
                new_phone = st.text_input("Téléphone *", placeholder="+261 XX XXX XXXX", key="new_phone")
            
            if new_username and new_email and new_password and new_full_name and new_phone:
                new_user_data = {
                    'username': new_username.strip(),
                    'email': new_email.strip(),
                    'password': new_password,
                    'full_name': new_full_name.strip(),
                    'phone': new_phone.strip(),
                    'role': 'restaurant'
                }
        
        st.markdown("---")
    
    else:
        st.info("ℹ️ **Mode Restaurant:** Vous créez un restaurant pour votre compte")
    
    # Formulaire du restaurant
    with st.form("add_restaurant_form"):
        st.markdown("### 🏪 Informations générales")
        
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Nom du restaurant *", placeholder="Pizza Paradise")
            cuisine_type = st.text_input("Type de cuisine *", placeholder="Italien, Pizza, Fast-food...")
            phone = st.text_input("Téléphone *", placeholder="+261 XX XXX XXXX")
        
        with col2:
            email = st.text_input("Email *", placeholder="contact@restaurant.com")
            description = st.text_area("Description", placeholder="Les meilleures pizzas de la ville...")
        
        st.markdown("---")
        st.markdown("### 📍 Adresse")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            address = st.text_input("Adresse *", placeholder="123 Rue de la Pizza")
            city = st.text_input("Ville *", placeholder="Antananarivo")
        
        with col2:
            postal_code = st.text_input("Code postal *", placeholder="101")
            latitude = st.number_input("Latitude *", value=-18.8792, format="%.6f", help="Coordonnée GPS")
        
        with col3:
            longitude = st.number_input("Longitude *", value=47.5079, format="%.6f", help="Coordonnée GPS")
        
        st.markdown("---")
        st.markdown("### 💰 Tarifs et délais")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            delivery_fee = st.number_input("Frais de livraison (€)", min_value=0.0, value=2.5, step=0.5)
        
        with col2:
            minimum_order = st.number_input("Commande minimum (€)", min_value=0.0, value=10.0, step=1.0)
        
        with col3:
            average_delivery_time = st.number_input("Temps de livraison moyen (min)", min_value=1, value=30, step=5)
        
        st.markdown("---")
        
        submitted = st.form_submit_button("✅ Créer le restaurant", use_container_width=True, type="primary")
        
        if submitted:
            # Validation des champs obligatoires
            required_fields = {
                'Nom': name,
                'Type de cuisine': cuisine_type,
                'Téléphone': phone,
                'Email': email,
                'Adresse': address,
                'Ville': city,
                'Code postal': postal_code
            }
            
            missing = [k for k, v in required_fields.items() if not v or not str(v).strip()]
            
            if missing:
                st.error(f"❌ Champs obligatoires manquants: {', '.join(missing)}")
            
            elif is_admin and create_mode == "Utilisateur existant" and not owner_id:
                st.error("❌ Veuillez sélectionner un propriétaire pour le restaurant")
            
            elif is_admin and create_mode == "Nouvel utilisateur" and not new_user_data:
                st.error("❌ Veuillez remplir toutes les informations du nouvel utilisateur")
            
            else:
                # Validation email et téléphone
                if '@' not in email:
                    st.error("❌ Email invalide")
                elif not phone.startswith('+'):
                    st.warning("⚠️ Le téléphone devrait commencer par + (ex: +261...)")
                else:
                    # 🔥 NOUVEAU: Créer d'abord l'utilisateur si nécessaire
                    if is_admin and create_mode == "Nouvel utilisateur":
                        with st.spinner("Création de l'utilisateur..."):
                            try:
                                user_result = client.post('/api/auth/register', new_user_data)
                                
                                if user_result and user_result.get('id'):
                                    owner_id = user_result.get('id')
                                    st.success(f"✅ Utilisateur créé avec succès! ID: {owner_id}")
                                else:
                                    st.error("❌ Erreur lors de la création de l'utilisateur")
                                    st.stop()
                            
                            except Exception as e:
                                st.error(f"❌ Erreur lors de la création de l'utilisateur: {e}")
                                st.stop()
                    
                    # Préparer les données du restaurant
                    restaurant_data = {
                        'name': name.strip(),
                        'description': description.strip() if description else "",
                        'cuisine_type': cuisine_type.strip(),
                        'phone': phone.strip(),
                        'email': email.strip(),
                        'address': address.strip(),
                        'city': city.strip(),
                        'postal_code': postal_code.strip(),
                        'latitude': float(latitude),
                        'longitude': float(longitude),
                        'delivery_fee': float(delivery_fee),
                        'minimum_order': float(minimum_order),
                        'average_delivery_time': int(average_delivery_time)
                    }
                    
                    # 🔥 NOUVEAU: Ajouter owner_id si admin
                    if is_admin and owner_id:
                        restaurant_data['owner_id'] = owner_id
                    
                    # Créer le restaurant
                    with st.spinner("Création du restaurant..."):
                        try:
                            result = client.post('/api/restaurants/', restaurant_data)
                            
                            if result:
                                st.success(f"✅ Restaurant '{name}' créé avec succès!")
                                st.balloons()
                                st.info("💡 N'oubliez pas d'ajouter des items au menu !")
                                
                                if isinstance(result, dict) and 'id' in result:
                                    st.success(f"🆔 ID du restaurant: {result['id']}")
                                
                                if is_admin and owner_id:
                                    st.success(f"👤 Propriétaire: ID {owner_id}")
                            else:
                                st.error("❌ Erreur lors de la création du restaurant")
                        
                        except Exception as e:
                            st.error(f"❌ Erreur lors de la création: {e}")


def render_restaurants_stats(client):
    """Affiche les statistiques des restaurants"""
    st.subheader("📊 Statistiques des restaurants")
    
    with st.spinner("Chargement des statistiques..."):
        try:
            restaurants_response = client.get('/api/restaurants/', {'skip': 0, 'limit': 1000})
            orders_response = client.get('/api/orders/', params={'skip': 0, 'limit': 1000})
        except Exception as e:
            st.error(f"❌ Erreur lors du chargement des données: {e}")
            return
    
    if not restaurants_response:
        st.error("❌ Impossible de charger les restaurants")
        return
    
    if isinstance(restaurants_response, dict):
        restaurants = restaurants_response.get('items', [])
    elif isinstance(restaurants_response, list):
        restaurants = restaurants_response
    else:
        restaurants = []
    
    if isinstance(orders_response, dict):
        orders = orders_response.get('items', [])
    elif isinstance(orders_response, list):
        orders = orders_response
    else:
        orders = []
    
    if not restaurants:
        st.info("ℹ️ Aucun restaurant enregistré")
        return
    
    # Métriques
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🏪 Total restaurants", len(restaurants))
    
    with col2:
        open_count = sum(1 for r in restaurants if r.get('is_open'))
        st.metric("🟢 Ouverts", open_count)
    
    with col3:
        ratings = [r.get('average_rating', 0) or 0 for r in restaurants]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0
        st.metric("⭐ Note moyenne", f"{avg_rating:.2f}/5")
    
    with col4:
        total_revenue = sum(
            o.get('total_price', 0) or 0 
            for o in orders 
            if o.get('status') == 'delivered'
        )
        st.metric("💰 Revenus totaux", format_currency(total_revenue))
    
    st.markdown("---")
    
    # Graphiques
    try:
        from components.charts import render_pie_chart, render_bar_chart
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🍕 Répartition par type de cuisine")
            
            cuisine_counts = {}
            
            for restaurant in restaurants:
                cuisine = restaurant.get('cuisine_type', 'Autre') or 'Autre'
                cuisine_counts[cuisine] = cuisine_counts.get(cuisine, 0) + 1
            
            if cuisine_counts:
                df = pd.DataFrame([
                    {'Cuisine': k, 'Nombre': v}
                    for k, v in sorted(cuisine_counts.items(), key=lambda x: x[1], reverse=True)[:10]
                ])
                
                render_pie_chart(df, 'Cuisine', 'Nombre', 'Types de cuisine')
            else:
                st.info("Aucune donnée")
        
        with col2:
            st.subheader("🏆 Top 10 restaurants par revenus")
            
            restaurant_revenues = {}
            
            for order in orders:
                if order.get('status') == 'delivered':
                    restaurant_id = order.get('restaurant_id')
                    if restaurant_id:
                        current = restaurant_revenues.get(restaurant_id, 0)
                        restaurant_revenues[restaurant_id] = current + (order.get('total_price', 0) or 0)
            
            top_restaurants = []
            
            for restaurant in restaurants:
                restaurant_id = restaurant.get('id')
                revenue = restaurant_revenues.get(restaurant_id, 0)
                
                if revenue > 0:
                    top_restaurants.append({
                        'Restaurant': restaurant.get('name', 'N/A'),
                        'Revenus': revenue
                    })
            
            top_restaurants = sorted(top_restaurants, key=lambda x: x['Revenus'], reverse=True)[:10]
            
            if top_restaurants:
                df = pd.DataFrame([
                    {
                        'Restaurant': r['Restaurant'],
                        'Revenus (€)': r['Revenus']
                    }
                    for r in top_restaurants
                ])
                
                render_bar_chart(
                    df,
                    'Restaurant',
                    'Revenus (€)',
                    'Top 10 par revenus',
                    color="#28B463"
                )
            else:
                st.info("Aucune donnée")
    
    except ImportError:
        st.warning("⚠️ Module 'components.charts' non disponible. Graphiques désactivés.")
    
    st.markdown("---")
    
    # Tableau détaillé
    st.subheader("📋 Performance détaillée")
    
    perf_data = []
    for restaurant in restaurants:
        restaurant_id = restaurant.get('id')
        restaurant_orders = [o for o in orders if o.get('restaurant_id') == restaurant_id]
        
        total_orders = len(restaurant_orders)
        delivered = sum(1 for o in restaurant_orders if o.get('status') == 'delivered')
        revenue = sum(
            o.get('total_price', 0) or 0 
            for o in restaurant_orders 
            if o.get('status') == 'delivered'
        )
        avg_order = revenue / delivered if delivered > 0 else 0
        
        perf_data.append({
            'Nom': restaurant.get('name', 'N/A'),
            'Ville': restaurant.get('city', 'N/A'),
            'Type': restaurant.get('cuisine_type', 'N/A'),
            'Commandes': total_orders,
            'Livrées': delivered,
            'Note': f"{restaurant.get('average_rating', 0) or 0:.1f}⭐",
            'Revenus': format_currency(revenue),
            'Panier moyen': format_currency(avg_order),
            'Statut': '🟢' if restaurant.get('is_open') else '🔴'
        })
    
    if perf_data:
        df_perf = pd.DataFrame(perf_data)
        st.dataframe(df_perf, use_container_width=True, hide_index=True)
    else:
        st.info("Aucune donnée de performance disponible")


if __name__ == "__main__":
    render_restaurants()