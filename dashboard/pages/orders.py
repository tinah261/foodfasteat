"""
Page Commandes - Gestion des commandes
"""
import streamlit as st
import pandas as pd
from services.api_client import APIClient
from utils.helpers import (
    format_currency,
    format_datetime,
    get_status_color,
    get_status_label,
    get_payment_method_label
)


def render_orders():
    """Affiche la page de gestion des commandes"""
    st.title("📦 Gestion des Commandes")
    
    client = APIClient()
    
    # Tabs
    tab1, tab2 = st.tabs(["📋 Liste des commandes", "📊 Statistiques"])
    
    with tab1:
        render_orders_list(client)
    
    with tab2:
        render_orders_stats(client)


def render_orders_list(client):
    """Affiche la liste des commandes"""
    st.subheader("Liste des commandes")
    
    # Filtres
    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
    
    with col1:
        search_query = st.text_input("🔍 Rechercher", placeholder="Numéro de commande...", key="search_order")
    
    with col2:
        filter_status = st.selectbox(
            "Filtrer par statut",
            ["Tous", "En attente", "Confirmée", "En préparation", "Prête", 
             "Récupérée", "En livraison", "Livrée", "Annulée"],
            key="filter_status"
        )
    
    with col3:
        filter_payment = st.selectbox(
            "Mode de paiement",
            ["Tous", "Carte bancaire", "Espèces", "Mobile Money"],
            key="filter_payment"
        )
    
    with col4:
        if st.button("🔄 Rafraîchir", use_container_width=True):
            st.rerun()
    
    # Récupérer les données
    with st.spinner("Chargement des commandes..."):
        params = {'skip': 0, 'limit': 1000}  # ✅ CORRECTION 1: Format correct
        
        # Mapper les filtres
        status_map = {
            "En attente": "pending",
            "Confirmée": "confirmed",
            "En préparation": "preparing",
            "Prête": "ready",
            "Récupérée": "picked_up",
            "En livraison": "delivering",
            "Livrée": "delivered",
            "Annulée": "cancelled"
        }
        
        if filter_status != "Tous":
            params['status'] = status_map.get(filter_status)
        
        response = client.get('/api/orders/', params=params)
    
    if not response:
        st.error("❌ Impossible de charger les commandes")
        return
    
    # ✅ CORRECTION 2: Extraction correcte
    orders = response.get('items', []) if isinstance(response, dict) else (response or [])
    
    # Filtrer par recherche
    if search_query:
        orders = [
            o for o in orders
            if search_query.lower() in str(o.get('order_number', '')).lower()
        ]
    
    # Filtrer par paiement
    payment_map = {
        "Carte bancaire": "card",
        "Espèces": "cash",
        "Mobile Money": "mobile_money"
    }
    
    if filter_payment != "Tous":
        payment_code = payment_map.get(filter_payment)
        orders = [o for o in orders if o.get('payment_method') == payment_code]
    
    # Affichage
    total = response.get('total', len(orders)) if isinstance(response, dict) else len(orders)
    st.caption(f"Total: {total} commande(s) | Affichées: {len(orders)}")
    
    if not orders:
        st.info("ℹ️ Aucune commande trouvée")
        return
    
    # Pagination
    items_per_page = 10
    total_pages = max(1, (len(orders) - 1) // items_per_page + 1)
    
    if 'orders_page' not in st.session_state:
        st.session_state.orders_page = 0
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("◀ Précédent", key="prev_page") and st.session_state.orders_page > 0:
            st.session_state.orders_page -= 1
            st.rerun()
    
    with col2:
        st.markdown(f"<div style='text-align: center;'>Page {st.session_state.orders_page + 1} / {total_pages}</div>", unsafe_allow_html=True)
    
    with col3:
        if st.button("Suivant ▶", key="next_page") and st.session_state.orders_page < total_pages - 1:
            st.session_state.orders_page += 1
            st.rerun()
    
    # Commandes de la page actuelle
    start_idx = st.session_state.orders_page * items_per_page
    end_idx = start_idx + items_per_page
    page_orders = orders[start_idx:end_idx]
    
    # Afficher les commandes
    for order in page_orders:
        status = order.get('status', 'unknown')
        status_label = get_status_label(status)
        status_color = get_status_color(status)
        
        # Badge de statut
        courier_id = order.get('courier_id')
        courier_badge = f" 🚴 Livreur #{courier_id}" if courier_id else ""
        
        with st.expander(f"Commande {order.get('order_number')} - {status_label}{courier_badge}", expanded=False):
            col1, col2, col3 = st.columns([2, 2, 1])
            
            with col1:
                st.markdown("### 📋 Informations")
                st.markdown(f"**N°:** {order.get('order_number')}")
                st.markdown(f"**Restaurant ID:** {order.get('restaurant_id')}")
                st.markdown(f"**Client ID:** {order.get('customer_id')}")
                
                if courier_id:
                    st.markdown(f"**Livreur ID:** {courier_id}")
                else:
                    st.markdown(f"**Livreur:** ⚠️ Non assigné")
                
                st.markdown(f"**Date:** {format_datetime(order.get('created_at'))}")
                
                # Statut avec couleur
                st.markdown(f"**Statut:** <span style='color: {status_color}; font-weight: bold;'>{status_label}</span>", unsafe_allow_html=True)
            
            with col2:
                st.markdown("### 🚚 Livraison")
                st.markdown(f"**Adresse:** {order.get('delivery_address', 'N/A')}")
                st.markdown(f"**Ville:** {order.get('delivery_city', 'N/A')}")
                st.markdown(f"**Téléphone:** {order.get('customer_phone', 'N/A')}")
                
                # Distance et frais
                distance_km = order.get('delivery_distance_km', 0)
                delivery_fee = order.get('delivery_fee', 0)
                estimated_time = order.get('estimated_delivery_time', 0)
                
                st.markdown(f"**📍 Distance:** {distance_km:.2f} km")
                st.markdown(f"**💰 Frais de livraison:** {format_currency(delivery_fee)}")
                st.markdown(f"**⏱️ Temps estimé:** {estimated_time} min")
                
                st.markdown(f"**💳 Paiement:** {get_payment_method_label(order.get('payment_method', 'N/A'))}")
                st.markdown(f"**💵 Total:** {format_currency(order.get('total_price', 0))}")
            
            with col3:
                st.markdown("### ⚙️ Actions")
                
                # Changer le statut
                current_status = order.get('status')
                
                status_flow = {
                    'pending': 'confirmed',
                    'confirmed': 'preparing',
                    'preparing': 'ready',
                    'ready': 'picked_up',
                    'picked_up': 'delivering',
                    'delivering': 'delivered'
                }
                
                next_status = status_flow.get(current_status)
                
                if next_status:
                    next_label = get_status_label(next_status)
                    
                    # ✅ CORRECTION 3: Avertissement si passage à "ready" sans livreur disponible
                    if next_status == 'ready' and not courier_id:
                        st.warning("⚠️ Attribution d'un livreur nécessaire")
                    
                    if st.button(
                        f"▶️ Passer à: {next_label}", 
                        key=f"next_{order.get('id')}", 
                        use_container_width=True,
                        type="primary"
                    ):
                        with st.spinner(f"Passage à {next_label}..."):
                            # ✅ CORRECTION 4: Gestion d'erreur améliorée
                            try:
                                result = client.patch(
                                    f"/api/orders/{order.get('id')}/status",
                                    {'status': next_status}
                                )
                                
                                if result:
                                    st.success(f"✅ Statut mis à jour: {next_label}")
                                    
                                    # Si passage à "ready", vérifier si livreur assigné
                                    if next_status == 'ready' and result.get('courier_id'):
                                        st.success(f"🚴 Livreur #{result.get('courier_id')} assigné automatiquement!")
                                    
                                    st.rerun()
                                else:
                                    st.error("❌ Erreur lors de la mise à jour")
                            except Exception as e:
                                st.error(f"❌ Erreur: {str(e)}")
                                
                                # ✅ CORRECTION 5: Message spécifique pour l'erreur de livreur
                                if next_status == 'ready':
                                    st.error("⚠️ Aucun livreur disponible. Vérifiez que :")
                                    st.markdown("- Au moins un livreur est en ligne (is_available=true)")
                                    st.markdown("- Le livreur a sa position GPS définie")
                                    st.markdown("- La distance est dans la zone du livreur")
                
                # Annuler la commande
                if current_status not in ['delivered', 'cancelled']:
                    if st.button(
                        "❌ Annuler", 
                        key=f"cancel_{order.get('id')}", 
                        use_container_width=True, 
                        type="secondary"
                    ):
                        confirm_key = f"confirm_cancel_{order.get('id')}"
                        if st.session_state.get(confirm_key):
                            with st.spinner("Annulation..."):
                                result = client.patch(
                                    f"/api/orders/{order.get('id')}/status",
                                    {'status': 'cancelled'}
                                )
                            
                            if result:
                                st.success("✅ Commande annulée")
                                st.session_state.pop(confirm_key, None)
                                st.rerun()
                            else:
                                st.error("❌ Erreur lors de l'annulation")
                        else:
                            st.session_state[confirm_key] = True
                            st.warning("⚠️ Cliquez à nouveau pour confirmer")
            
            # Détails des items
            st.markdown("---")
            st.markdown("### 🍕 Articles commandés")
            
            items = order.get('items', [])
            
            if items:
                items_data = []
                
                for item in items:
                    items_data.append({
                        'Nom': item.get('name', 'N/A'),
                        'Quantité': item.get('quantity', 0),
                        'Prix unitaire': format_currency(item.get('price', 0)),
                        'Sous-total': format_currency(item.get('subtotal', 0))
                    })
                
                df_items = pd.DataFrame(items_data)
                st.dataframe(df_items, use_container_width=True, hide_index=True)
                
                # Récapitulatif
                col1, col2 = st.columns(2)
                
                with col2:
                    st.markdown("**Récapitulatif:**")
                    st.markdown(f"- Sous-total: {format_currency(order.get('subtotal', 0))}")
                    st.markdown(f"- Frais de livraison: {format_currency(order.get('delivery_fee', 0))}")
                    st.markdown(f"- Taxes: {format_currency(order.get('tax', 0))}")
                    
                    discount = order.get('discount', 0)
                    if discount > 0:
                        st.markdown(f"- Remise: -{format_currency(discount)}")
                    
                    st.markdown(f"**Total: {format_currency(order.get('total_price', 0))}**")
            else:
                st.info("ℹ️ Aucun article")
            
            # Notes du client
            customer_notes = order.get('customer_notes')
            if customer_notes:
                st.markdown("---")
                st.markdown("### 💬 Notes du client")
                st.info(customer_notes)


def render_orders_stats(client):
    """Affiche les statistiques des commandes"""
    st.subheader("📊 Statistiques des commandes")
    
    with st.spinner("Chargement des statistiques..."):
        response = client.get('/api/orders/', params={'skip': 0, 'limit': 1000})
    
    if not response:
        st.error("❌ Impossible de charger les données")
        return
    
    orders = response.get('items', []) if isinstance(response, dict) else (response or [])
    
    if not orders:
        st.info("ℹ️ Aucune commande enregistrée")
        return
    
    # Métriques
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📦 Total commandes", len(orders))
    
    with col2:
        delivered = sum(1 for o in orders if o.get('status') == 'delivered')
        delivery_rate = (delivered / len(orders) * 100) if orders else 0
        st.metric("✅ Livrées", delivered, f"{delivery_rate:.0f}%")
    
    with col3:
        active = sum(1 for o in orders if o.get('status') not in ['delivered', 'cancelled'])
        st.metric("🔄 En cours", active)
    
    with col4:
        cancelled = sum(1 for o in orders if o.get('status') == 'cancelled')
        cancel_rate = (cancelled / len(orders) * 100) if orders else 0
        st.metric("❌ Annulées", cancelled, f"{cancel_rate:.0f}%")
    
    st.markdown("---")
    
    # Graphiques
    from components.charts import render_pie_chart, render_bar_chart
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Répartition par statut")
        
        status_counts = {}
        
        for order in orders:
            status = get_status_label(order.get('status', 'unknown'))
            status_counts[status] = status_counts.get(status, 0) + 1
        
        if status_counts:
            df = pd.DataFrame([
                {'Statut': k, 'Nombre': v}
                for k, v in status_counts.items()
            ])
            
            render_pie_chart(df, 'Statut', 'Nombre', 'Répartition par statut')
        else:
            st.info("Aucune donnée")
    
    with col2:
        st.subheader("💳 Répartition par mode de paiement")
        
        payment_counts = {}
        
        for order in orders:
            payment = get_payment_method_label(order.get('payment_method', 'unknown'))
            payment_counts[payment] = payment_counts.get(payment, 0) + 1
        
        if payment_counts:
            df = pd.DataFrame([
                {'Mode': k, 'Nombre': v}
                for k, v in payment_counts.items()
            ])
            
            render_pie_chart(df, 'Mode', 'Nombre', 'Modes de paiement')
        else:
            st.info("Aucune donnée")
    
    st.markdown("---")
    
    # Revenus
    st.subheader("💰 Revenus")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_revenue = sum(o.get('total_price', 0) for o in orders if o.get('status') == 'delivered')
        st.metric("Revenus totaux", format_currency(total_revenue))
    
    with col2:
        avg_order = total_revenue / delivered if delivered > 0 else 0
        st.metric("Panier moyen", format_currency(avg_order))
    
    with col3:
        total_delivery_fees = sum(o.get('delivery_fee', 0) for o in orders if o.get('status') == 'delivered')
        st.metric("Frais de livraison totaux", format_currency(total_delivery_fees))
    
    st.markdown("---")
    
    # ✅ NOUVEAU: Statistiques sur l'attribution des livreurs
    st.subheader("🚴 Attribution des livreurs")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        orders_with_courier = sum(1 for o in orders if o.get('courier_id'))
        st.metric("Commandes avec livreur", orders_with_courier)
    
    with col2:
        orders_without_courier = sum(1 for o in orders if not o.get('courier_id') and o.get('status') not in ['pending', 'confirmed', 'cancelled'])
        st.metric("⚠️ Sans livreur (problème)", orders_without_courier)
    
    with col3:
        avg_distance = sum(o.get('delivery_distance_km', 0) for o in orders) / len(orders) if orders else 0
        st.metric("Distance moyenne", f"{avg_distance:.2f} km")