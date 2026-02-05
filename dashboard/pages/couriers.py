"""
Page Couriers - Gestion des livreurs
"""
import streamlit as st
import pandas as pd
from services.api_client import APIClient
from utils.helpers import format_datetime, format_phone, format_distance


def render_couriers():
    """Affiche la page de gestion des livreurs"""
    st.title("🚴 Gestion des Livreurs")
    
    client = APIClient()
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📋 Liste des livreurs", "➕ Ajouter un livreur", "📊 Statistiques"])
    
    with tab1:
        render_couriers_list(client)
    
    with tab2:
        render_add_courier(client)
    
    with tab3:
        render_couriers_stats(client)


def render_couriers_list(client):
    """Affiche la liste des livreurs"""
    st.subheader("Liste des livreurs")
    
    # Filtres
    col1, col2, col3 = st.columns([3, 2, 1])
    
    with col1:
        search_query = st.text_input("🔍 Rechercher", placeholder="Nom, telephone...", key="search_courier")
    
    with col2:
        filter_availability = st.selectbox(
            "Filtrer par disponibilite",
            ["Tous", "Disponibles", "Occupes"],
            key="filter_availability"
        )
    
    with col3:
        if st.button("🔄 Rafraichir", use_container_width=True):
            st.rerun()
    
    # Récupérer les données
    with st.spinner("Chargement des livreurs..."):
        params = {'skip': 0, 'limit': 1000}  # ✅ CORRECTION 1: Ajouter skip et augmenter limit
        
        if filter_availability == "Disponibles":
            params['is_available'] = True
        elif filter_availability == "Occupes":
            params['is_available'] = False
        
        response = client.get('/api/couriers/', params)
    
    if not response:
        st.error("❌ Impossible de charger les livreurs")
        return
    
    # ✅ CORRECTION 2: Extraire les items correctement
    couriers = response.get('items', []) if isinstance(response, dict) else (response or [])
    
    # Filtrer par recherche
    if search_query:
        search_lower = search_query.lower()
        couriers = [
            c for c in couriers
            if search_lower in f"{c.get('first_name', '')} {c.get('last_name', '')}".lower()
            or search_lower in str(c.get('phone', '')).lower()
            or search_lower in str(c.get('vehicle_plate_number', '')).lower()
        ]
    
    # Affichage
    total = response.get('total', len(couriers)) if isinstance(response, dict) else len(couriers)
    st.caption(f"Total: {total} livreur(s) | Affichés: {len(couriers)}")
    
    if not couriers:
        st.info("ℹ️ Aucun livreur trouvé")
        return
    
    # Afficher les livreurs
    for courier in couriers:
        is_available = courier.get('is_available', False)
        is_active = courier.get('is_active', True)
        full_name = f"{courier.get('first_name', '')} {courier.get('last_name', '')}"
        current_orders = courier.get('current_orders', 0)
        
        # ✅ CORRECTION 3: Badge de statut plus clair
        if not is_active:
            status_badge = "🔴 Inactif"
            status_color = "red"
        elif current_orders > 0:
            status_badge = f"🟡 En livraison ({current_orders})"
            status_color = "orange"
        elif is_available:
            status_badge = "🟢 Disponible"
            status_color = "green"
        else:
            status_badge = "⚫ Hors ligne"
            status_color = "gray"
        
        with st.expander(f"{full_name} - {status_badge}", expanded=False):
            col1, col2, col3 = st.columns([2, 2, 1])
            
            with col1:
                st.markdown("### 👤 Informations personnelles")
                st.markdown(f"**ID:** {courier.get('id')}")
                st.markdown(f"**Nom:** {full_name}")
                
                # ✅ CORRECTION 4: Récupérer le téléphone depuis l'utilisateur si disponible
                user_data = courier.get('user', {})
                phone = courier.get('phone') or user_data.get('phone', 'N/A')
                email = courier.get('email') or user_data.get('email', 'N/A')
                
                st.markdown(f"**Téléphone:** {format_phone(phone)}")
                st.markdown(f"**Email:** {email}")
                
                vehicle_type_labels = {
                    'bicycle': '🚲 Vélo',
                    'motorcycle': '🏍️ Moto',
                    'car': '🚗 Voiture',
                    'scooter': '🛵 Scooter'
                }
                
                vehicle_type = vehicle_type_labels.get(
                    courier.get('vehicle_type', 'unknown'),
                    f"❓ {courier.get('vehicle_type', 'N/A')}"
                )
                
                st.markdown(f"**Type de véhicule:** {vehicle_type}")
            
            with col2:
                st.markdown("### 🚗 Véhicule & Performance")
                st.markdown(f"**Modèle véhicule:** {courier.get('vehicle_model', 'N/A')}")
                st.markdown(f"**Plaque:** {courier.get('vehicle_plate_number', 'N/A')}")
                st.markdown(f"**Permis:** {courier.get('driver_license_number', 'N/A')}")
                
                avg_rating = courier.get('average_rating', 0)
                total_ratings = courier.get('total_ratings', 0)
                st.markdown(f"**Note moyenne:** ⭐ {avg_rating:.1f}/5 ({total_ratings} avis)")
                
                total_deliveries = courier.get('total_deliveries', 0)
                successful = courier.get('successful_deliveries', 0)
                success_rate = (successful / total_deliveries * 100) if total_deliveries > 0 else 0
                
                st.markdown(f"**Livraisons:** {successful}/{total_deliveries} (✅ {success_rate:.0f}%)")
                st.markdown(f"**Revenus totaux:** 💰 {courier.get('total_earnings', 0):.2f} €")
                
                st.markdown(f"**Statut:** :{status_color}[{status_badge}]")
            
            with col3:
                st.markdown("### ⚙️ Actions")
                
                # ✅ CORRECTION 5: Toggle disponibilité avec vérification
                if is_active:
                    if current_orders > 0:
                        st.warning(f"⚠️ {current_orders} livraison(s) en cours")
                        toggle_disabled = True
                        toggle_help = "Impossible de changer le statut avec des livraisons en cours"
                    else:
                        toggle_disabled = False
                        toggle_help = None
                    
                    toggle_text = "🔴 Passer hors ligne" if is_available else "🟢 Passer en ligne"
                    
                    if st.button(
                        toggle_text, 
                        key=f"toggle_courier_{courier.get('id')}", 
                        use_container_width=True,
                        disabled=toggle_disabled,
                        help=toggle_help
                    ):
                        with st.spinner("Mise à jour..."):
                            result = client.patch(
                                f"/api/couriers/{courier.get('id')}/toggle-availability"
                            )
                        
                        if result:
                            st.success("✅ Statut mis à jour")
                            st.rerun()
                        else:
                            st.error("❌ Erreur lors de la mise à jour")
                else:
                    st.info("ℹ️ Livreur inactif")
                
                # ✅ CORRECTION 6: Voir localisation avec carte
                current_lat = courier.get('current_latitude')
                current_lon = courier.get('current_longitude')
                
                if current_lat and current_lon:
                    if st.button("📍 Voir position", key=f"view_location_{courier.get('id')}", use_container_width=True):
                        st.info(f"📍 Position: {current_lat:.6f}, {current_lon:.6f}")
                        
                        # ✅ CORRECTION 7: Afficher une vraie carte
                        try:
                            map_data = pd.DataFrame({
                                'lat': [current_lat],
                                'lon': [current_lon]
                            })
                            st.map(map_data, zoom=13)
                        except Exception as e:
                            st.error(f"Erreur d'affichage de la carte: {e}")
                else:
                    st.caption("📍 Position non disponible")
                
                # ✅ CORRECTION 8: Historique des livraisons
                if st.button("📜 Historique", key=f"history_{courier.get('id')}", use_container_width=True):
                    st.session_state[f'show_history_{courier.get("id")}'] = True
                
                # Supprimer (Admin seulement)
                if st.button(
                    "🗑️ Supprimer", 
                    key=f"delete_courier_{courier.get('id')}", 
                    use_container_width=True, 
                    type="secondary"
                ):
                    confirm_key = f"confirm_delete_courier_{courier.get('id')}"
                    if st.session_state.get(confirm_key):
                        with st.spinner("Suppression..."):
                            result = client.delete(f"/api/couriers/{courier.get('id')}")
                        
                        if result:
                            st.success("✅ Livreur supprimé")
                            st.session_state.pop(confirm_key, None)
                            st.rerun()
                        else:
                            st.error("❌ Erreur lors de la suppression")
                    else:
                        st.session_state[confirm_key] = True
                        st.warning("⚠️ Cliquez à nouveau pour confirmer")
            
            # ✅ CORRECTION 9: Informations supplémentaires améliorées
            st.markdown("---")
            st.markdown("## ℹ️ Informations complémentaires")

            with st.container():
                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("**📞 Contact d'urgence:**")
                    st.markdown(f"- Nom: {courier.get('emergency_contact_name', 'N/A')}")
                    st.markdown(f"- Tél: {format_phone(courier.get('emergency_contact_phone', 'N/A'))}")
                    
                    st.markdown("**📊 Statistiques:**")
                    st.markdown(f"- Livraisons réussies: {courier.get('successful_deliveries', 0)}")
                    st.markdown(f"- Annulations: {courier.get('cancelled_deliveries', 0)}")
                
                with col2:
                    st.markdown("**⚙️ Paramètres:**")
                    st.markdown(f"- Distance max: {format_distance(courier.get('max_delivery_distance', 0))}")
                    st.markdown(f"- Actif: {'✅ Oui' if is_active else '❌ Non'}")
                    
                    st.markdown("**📅 Dates:**")
                    st.markdown(f"- Création: {format_datetime(courier.get('created_at', ''))}")
                    
                    last_update = courier.get('last_location_update')
                    if last_update:
                        st.markdown(f"- Dernière position: {format_datetime(last_update)}")
            
            # ✅ CORRECTION 10: Afficher l'historique si demandé
            if st.session_state.get(f'show_history_{courier.get("id")}'):
                st.markdown("---")
                st.markdown("## 📜 Historique des livraisons")

                with st.container():
                    with st.spinner("Chargement de l'historique..."):
                        orders_response = client.get('/api/orders/', params={
                            'courier_id': courier.get('id'),
                            'skip': 0,
                            'limit': 100
                        })
                    
                    if orders_response:
                        orders = orders_response.get('items', [])
                        
                        if orders:
                            df_orders = pd.DataFrame([
                                {
                                    'N°': o.get('order_number', 'N/A'),
                                    'Date': format_datetime(o.get('created_at', '')),
                                    'Statut': o.get('status', 'N/A'),
                                    'Montant': f"{o.get('total_price', 0):.2f} €"
                                }
                                for o in orders
                            ])
                            
                            st.dataframe(df_orders, use_container_width=True, hide_index=True)
                        else:
                            st.info("Aucune livraison trouvée")
                    else:
                        st.error("Erreur lors du chargement de l'historique")
                    
                    if st.button("❌ Fermer", key=f"close_history_{courier.get('id')}"):
                        st.session_state[f'show_history_{courier.get("id")}'] = False
                        st.rerun()


def render_add_courier(client):
    """Formulaire d'ajout de livreur"""
    st.subheader("➕ Ajouter un nouveau livreur")
    
    # ✅ CORRECTION 11: Instructions plus claires
    st.info("ℹ️ **Important:** Vous devez être connecté avec un compte 'courier' pour créer votre profil de livreur.")
    st.warning("⚠️ Si vous êtes admin, créez d'abord un compte utilisateur avec le rôle 'courier' dans la page Utilisateurs, puis connectez-vous avec ce compte.")
    
    with st.form("add_courier_form"):
        st.markdown("### 👤 Informations personnelles")
        
        col1, col2 = st.columns(2)
        
        with col1:
            first_name = st.text_input("Prénom *", placeholder="Jean")
            last_name = st.text_input("Nom *", placeholder="Dupont")
        
        with col2:
            phone = st.text_input("Téléphone", placeholder="+261 XX XXX XXXX", help="Optionnel si déjà dans le compte utilisateur")
            email = st.text_input("Email", placeholder="jean@example.com", help="Optionnel si déjà dans le compte utilisateur")
        
        st.markdown("---")
        st.markdown("### 🚗 Informations véhicule")
        
        col1, col2 = st.columns(2)
        
        with col1:
            vehicle_type = st.selectbox(
                "Type de véhicule *",
                ["bicycle", "motorcycle", "scooter", "car"],
                format_func=lambda x: {
                    'bicycle': '🚲 Vélo',
                    'motorcycle': '🏍️ Moto',
                    'scooter': '🛵 Scooter',
                    'car': '🚗 Voiture'
                }[x]
            )
            
            vehicle_model = st.text_input("Modèle *", placeholder="Honda CBR 250R")
        
        with col2:
            vehicle_plate_number = st.text_input("Plaque d'immatriculation *", placeholder="ABC-123-TN")
            
            driver_license_number = st.text_input("Numéro de permis *", placeholder="DL123456789")
        
        st.markdown("---")
        st.markdown("### 📞 Contact d'urgence")
        
        col1, col2 = st.columns(2)
        
        with col1:
            emergency_contact_name = st.text_input("Nom du contact *", placeholder="Marie Dupont")
        
        with col2:
            emergency_contact_phone = st.text_input("Téléphone du contact *", placeholder="+261 XX XXX XXXX")
        
        st.markdown("---")
        
        max_delivery_distance = st.number_input(
            "Distance maximale de livraison (km)",
            min_value=1.0,
            max_value=50.0,
            value=15.0,
            step=1.0,
            help="Distance maximale que vous acceptez de parcourir pour une livraison"
        )
        
        submitted = st.form_submit_button("✅ Créer le profil livreur", use_container_width=True, type="primary")
        
        if submitted:
            # ✅ CORRECTION 12: Validation améliorée
            required_fields = {
                'Prénom': first_name,
                'Nom': last_name,
                'Type de véhicule': vehicle_type,
                'Modèle': vehicle_model,
                'Plaque': vehicle_plate_number,
                'Permis': driver_license_number,
                'Contact d\'urgence (nom)': emergency_contact_name,
                'Contact d\'urgence (tél)': emergency_contact_phone
            }
            
            missing = [k for k, v in required_fields.items() if not v]
            
            if missing:
                st.error(f"❌ Champs obligatoires manquants: {', '.join(missing)}")
            else:
                data = {
                    'first_name': first_name,
                    'last_name': last_name,
                    'vehicle_type': vehicle_type,
                    'vehicle_model': vehicle_model,
                    'vehicle_plate_number': vehicle_plate_number,
                    'driver_license_number': driver_license_number,
                    'emergency_contact_name': emergency_contact_name,
                    'emergency_contact_phone': emergency_contact_phone,
                    'max_delivery_distance': max_delivery_distance
                }
                
                # Ajouter phone et email seulement s'ils sont fournis
                if phone:
                    data['phone'] = phone
                if email:
                    data['email'] = email
                
                with st.spinner("Création du profil..."):
                    result = client.post('/api/couriers/', data)
                
                if result:
                    st.success(f"✅ Profil livreur '{first_name} {last_name}' créé avec succès!")
                    st.balloons()
                    st.info("💡 N'oubliez pas de mettre à jour votre position GPS pour recevoir des livraisons.")
                else:
                    st.error("❌ Erreur lors de la création du profil. Vérifiez que vous êtes bien connecté avec un compte 'courier'.")


def render_couriers_stats(client):
    """Affiche les statistiques des livreurs"""
    st.subheader("📊 Statistiques des livreurs")
    
    with st.spinner("Chargement des statistiques..."):
        couriers_response = client.get('/api/couriers/', {'skip': 0, 'limit': 1000})
        orders_response = client.get('/api/orders/', params={'skip': 0, 'limit': 1000})
    
    if not couriers_response or not orders_response:
        st.error("❌ Impossible de charger les données")
        return
    
    # ✅ CORRECTION 13: Extraction correcte des items
    couriers = couriers_response.get('items', []) if isinstance(couriers_response, dict) else (couriers_response or [])
    orders = orders_response.get('items', []) if isinstance(orders_response, dict) else (orders_response or [])
    
    if not couriers:
        st.info("ℹ️ Aucun livreur enregistré")
        return
    
    # Métriques
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📦 Total livreurs", len(couriers))
    
    with col2:
        available = sum(1 for c in couriers if c.get('is_available'))
        st.metric("🟢 Disponibles", available)
    
    with col3:
        avg_rating = sum(c.get('average_rating', 0) for c in couriers) / len(couriers) if couriers else 0
        st.metric("⭐ Note moyenne", f"{avg_rating:.2f}/5")
    
    with col4:
        total_earnings = sum(c.get('total_earnings', 0) for c in couriers)
        st.metric("💰 Revenus totaux", f"{total_earnings:.2f} €")
    
    st.markdown("---")
    
    # Graphiques
    from components.charts import render_pie_chart, render_bar_chart
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🚗 Répartition par type de véhicule")
        
        vehicle_counts = {}
        
        vehicle_labels = {
            'bicycle': '🚲 Vélo',
            'motorcycle': '🏍️ Moto',
            'scooter': '🛵 Scooter',
            'car': '🚗 Voiture'
        }
        
        for courier in couriers:
            vehicle = courier.get('vehicle_type', 'unknown')
            label = vehicle_labels.get(vehicle, vehicle.capitalize())
            vehicle_counts[label] = vehicle_counts.get(label, 0) + 1
        
        if vehicle_counts:
            df = pd.DataFrame([
                {'Véhicule': k, 'Nombre': v}
                for k, v in vehicle_counts.items()
            ])
            
            render_pie_chart(df, 'Véhicule', 'Nombre', 'Types de véhicules')
        else:
            st.info("Aucune donnée")
    
    with col2:
        st.subheader("🏆 Top 10 livreurs par note")
        
        top_couriers = sorted(
            [c for c in couriers if c.get('total_ratings', 0) > 0],  # ✅ Filtrer ceux qui ont des avis
            key=lambda x: (x.get('average_rating', 0), x.get('total_ratings', 0)),
            reverse=True
        )[:10]
        
        if top_couriers:
            df = pd.DataFrame([
                {
                    'Livreur': f"{c.get('first_name', '')} {c.get('last_name', '')}",
                    'Note': c.get('average_rating', 0)
                }
                for c in top_couriers
            ])
            
            render_bar_chart(
                df,
                'Livreur',
                'Note',
                'Top 10 par note',
                color="#9B59B6"
            )
        else:
            st.info("Aucun livreur avec avis")
    
    st.markdown("---")
    
    # ✅ CORRECTION 14: Tableau détaillé des performances
    st.subheader("📋 Performance détaillée")
    
    perf_data = []
    for courier in couriers:
        total_del = courier.get('total_deliveries', 0)
        success = courier.get('successful_deliveries', 0)
        cancelled = courier.get('cancelled_deliveries', 0)
        success_rate = (success / total_del * 100) if total_del > 0 else 0
        
        perf_data.append({
            'Nom': f"{courier.get('first_name', '')} {courier.get('last_name', '')}",
            'Livraisons': total_del,
            'Réussies': success,
            'Annulées': cancelled,
            'Taux réussite': f"{success_rate:.1f}%",
            'Note': f"{courier.get('average_rating', 0):.1f}⭐",
            'Revenus': f"{courier.get('total_earnings', 0):.2f} €",
            'Statut': '🟢' if courier.get('is_available') else '🔴'
        })
    
    df_perf = pd.DataFrame(perf_data)
    st.dataframe(df_perf, use_container_width=True, hide_index=True)