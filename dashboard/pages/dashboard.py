"""
Page Dashboard - Vue d'ensemble
"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from services.api_client import APIClient
from components.charts import (
    render_metric_card,
    render_line_chart,
    render_bar_chart,
    render_pie_chart
)
from utils.helpers import format_currency, format_datetime


def render_dashboard():
    """Affiche le tableau de bord principal"""
    st.title("📊 Dashboard - Vue d'ensemble")
    
    client = APIClient()
    
    # Récupérer les données
    with st.spinner("Chargement des données..."):
        try:
            # Récupérer les réponses et extraire les items
            restaurants_response = client.get('/api/restaurants/', params={'skip': 0, 'limit': 1000})
            orders_response = client.get('/api/orders/', params={'skip': 0, 'limit': 1000})
            users_response = client.get('/api/users/', params={'skip': 0, 'limit': 1000})
            
            # Extraire les items des réponses paginées
            restaurants_data = restaurants_response.get('items', []) if isinstance(restaurants_response, dict) else (restaurants_response or [])
            orders_data = orders_response.get('items', []) if isinstance(orders_response, dict) else (orders_response or [])
            users_data = users_response.get('items', []) if isinstance(users_response, dict) else (users_response or [])
            
        except Exception as e:
            st.error(f"❌ Erreur lors du chargement des données: {e}")
            restaurants_data = []
            orders_data = []
            users_data = []

    # Métriques principales
    st.subheader("📈 Métriques principales")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Restaurants
    with col1:
        total_restaurants = len(restaurants_data)
        open_restaurants = sum(1 for r in restaurants_data if r.get('is_open'))
        
        render_metric_card(
            label="Restaurants",
            value=total_restaurants,
            delta=f"{open_restaurants} ouverts",
            color="#3498DB"
        )
    
    # Commandes
    with col2:
        total_orders = len(orders_data)
        active_orders = sum(1 for o in orders_data if o.get('status') not in ['delivered', 'cancelled'])
        
        render_metric_card(
            label="Commandes",
            value=total_orders,
            delta=f"{active_orders} actives",
            color="#28B463"
        )
    
    # Utilisateurs
    with col3:
        total_users = len(users_data)
        clients = sum(1 for u in users_data if u.get('role') == 'client')
        
        render_metric_card(
            label="Utilisateurs",
            value=total_users,
            delta=f"{clients} clients",
            color="#F39C12"
        )
    
    # Revenus
    with col4:
        delivered_orders = [o for o in orders_data if o.get('status') == 'delivered']
        total_revenue = sum(o.get('total_price', 0) for o in delivered_orders)
        avg_order = total_revenue / len(delivered_orders) if delivered_orders else 0
        
        render_metric_card(
            label="Revenus totaux",
            value=format_currency(total_revenue),
            delta=f"Moy: {format_currency(avg_order)}",
            color="#9B59B6"
        )
    
    st.markdown("---")
    
    # Graphiques
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📅 Commandes par jour (30 derniers jours)")
        
        if orders_data:
            # Préparer les données
            orders_by_day = {}
            
            for i in range(30):
                date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
                orders_by_day[date] = 0
            
            for order in orders_data:
                created_at = order.get('created_at', '')
                if created_at:
                    # Gérer les formats de date possibles
                    try:
                        if 'T' in created_at:
                            date = created_at.split('T')[0]
                        else:
                            date = created_at[:10]
                        
                        if date in orders_by_day:
                            orders_by_day[date] += 1
                    except:
                        continue
            
            df_orders = pd.DataFrame([
                {'Date': k, 'Commandes': v}
                for k, v in sorted(orders_by_day.items())
            ])
            
            render_line_chart(
                df_orders,
                'Date',
                'Commandes',
                'Evolution des commandes',
                color="#3498DB"
            )
        else:
            st.info("ℹ️ Aucune donnée disponible")
    
    with col2:
        st.subheader("🏆 Top 5 Restaurants")
        
        if restaurants_data and orders_data:
            # Calculer le nombre de commandes par restaurant
            restaurants_orders = {}
            
            for order in orders_data:
                restaurant_id = order.get('restaurant_id')
                if restaurant_id:
                    restaurants_orders[restaurant_id] = restaurants_orders.get(restaurant_id, 0) + 1
            
            # Récupérer les noms des restaurants
            top_restaurants = []
            
            for restaurant in restaurants_data:
                restaurant_id = restaurant.get('id')
                order_count = restaurants_orders.get(restaurant_id, 0)
                
                if order_count > 0:
                    top_restaurants.append({
                        'Restaurant': restaurant.get('name', 'Unknown'),
                        'Commandes': order_count
                    })
            
            # Trier et prendre le top 5
            top_restaurants = sorted(top_restaurants, key=lambda x: x['Commandes'], reverse=True)[:5]
            
            if top_restaurants:
                df_top = pd.DataFrame(top_restaurants)
                render_bar_chart(
                    df_top,
                    'Restaurant',
                    'Commandes',
                    'Top Restaurants par commandes',
                    color="#28B463"
                )
            else:
                st.info("ℹ️ Aucune donnée disponible")
        else:
            st.info("ℹ️ Aucune donnée disponible")
    
    st.markdown("---")
    
    # Deuxième ligne de graphiques
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Répartition des commandes par statut")
        
        if orders_data:
            status_counts = {}
            
            status_labels = {
                'pending': 'En attente',
                'confirmed': 'Confirmée',
                'preparing': 'En préparation',
                'ready': 'Prête',
                'picked_up': 'Récupérée',
                'delivering': 'En livraison',
                'delivered': 'Livrée',
                'cancelled': 'Annulée'
            }
            
            for order in orders_data:
                status = order.get('status', 'unknown')
                label = status_labels.get(status, status.capitalize())
                status_counts[label] = status_counts.get(label, 0) + 1
            
            if status_counts:
                df_status = pd.DataFrame([
                    {'Statut': k, 'Nombre': v}
                    for k, v in status_counts.items()
                ])
                
                render_pie_chart(
                    df_status,
                    'Statut',
                    'Nombre',
                    'Répartition par statut'
                )
            else:
                st.info("ℹ️ Aucune donnée disponible")
        else:
            st.info("ℹ️ Aucune donnée disponible")
    
    with col2:
        st.subheader("💳 Modes de paiement")
        
        if orders_data:
            payment_counts = {}
            
            payment_labels = {
                'card': 'Carte bancaire',
                'cash': 'Espèces',
                'mobile_money': 'Mobile Money'
            }
            
            for order in orders_data:
                payment = order.get('payment_method', 'unknown')
                label = payment_labels.get(payment, payment.capitalize())
                payment_counts[label] = payment_counts.get(label, 0) + 1
            
            if payment_counts:
                df_payment = pd.DataFrame([
                    {'Mode': k, 'Nombre': v}
                    for k, v in payment_counts.items()
                ])
                
                render_pie_chart(
                    df_payment,
                    'Mode',
                    'Nombre',
                    'Répartition par mode de paiement'
                )
            else:
                st.info("ℹ️ Aucune donnée disponible")
        else:
            st.info("ℹ️ Aucune donnée disponible")
    
    st.markdown("---")
    
    # Dernières commandes
    st.subheader("📝 Dernières commandes")
    
    if orders_data:
        # Prendre les 10 dernières commandes
        recent_orders = sorted(
            orders_data,
            key=lambda x: x.get('created_at', ''),
            reverse=True
        )[:10]
        
        # Préparer le tableau
        table_data = []
        
        for order in recent_orders:
            # Récupérer le nom du restaurant
            restaurant_name = 'N/A'
            restaurant_id = order.get('restaurant_id')
            if restaurant_id:
                restaurant = next((r for r in restaurants_data if r.get('id') == restaurant_id), None)
                if restaurant:
                    restaurant_name = restaurant.get('name', 'N/A')
            
            # Récupérer le nom du client
            customer_name = 'N/A'
            customer_id = order.get('customer_id')
            if customer_id:
                customer = next((u for u in users_data if u.get('id') == customer_id), None)
                if customer:
                    customer_name = customer.get('full_name') or customer.get('username', 'N/A')
            
            status_labels = {
                'pending': '⏳ En attente',
                'confirmed': '✅ Confirmée',
                'preparing': '👨‍🍳 En préparation',
                'ready': '📦 Prête',
                'picked_up': '🚴 Récupérée',
                'delivering': '🚚 En livraison',
                'delivered': '✅ Livrée',
                'cancelled': '❌ Annulée'
            }
            
            status = order.get('status', 'unknown')
            status_display = status_labels.get(status, status.capitalize())
            
            table_data.append({
                'N°': order.get('order_number', 'N/A'),
                'Restaurant': restaurant_name,
                'Client': customer_name,
                'Total': format_currency(order.get('total_price', 0)),
                'Statut': status_display,
                'Date': format_datetime(order.get('created_at', ''))
            })
        
        if table_data:
            df_orders_table = pd.DataFrame(table_data)
            st.dataframe(df_orders_table, use_container_width=True, hide_index=True)
        else:
            st.info("ℹ️ Aucune commande récente")
    else:
        st.info("ℹ️ Aucune commande récente")
    
    # Bouton de rafraîchissement
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        if st.button("🔄 Rafraîchir les données", use_container_width=True, type="primary"):
            st.rerun()