"""
Page Analytics - Statistiques avancées
"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from services.api_client import APIClient
from utils.helpers import format_currency, format_datetime
from components.charts import (
    render_line_chart,
    render_bar_chart,
    render_pie_chart,
    render_area_chart
)


def render_analytics():
    """Affiche la page d'analytics avancées"""
    st.title("Analytics - Statistiques Avancees")
    
    client = APIClient()
    
    # Sélecteur de période
    col1, col2, col3 = st.columns([2, 2, 2])
    
    with col1:
        period = st.selectbox(
            "Periode",
            ["7 derniers jours", "30 derniers jours", "90 derniers jours", "Annee en cours"]
        )
    
    with col2:
        metric_type = st.selectbox(
            "Metrique",
            ["Revenus", "Commandes", "Nouveaux clients"]
        )
    
    with col3:
        if st.button("Rafraichir les donnees", use_container_width=True):
            st.rerun()
    
    st.markdown("---")
    
    # Récupérer les données
    with st.spinner("Chargement des donnees..."):
        restaurants_data = client.get('/api/restaurants/', params={'skip': 0, 'limit': 1000})
        orders_data = client.get('/api/orders/', params={'skip': 0, 'limit': 1000})
        users_data = client.get('/api/users/', params={'skip': 0, 'limit': 1000})
        couriers_data = client.get('/api/couriers/', params={'skip': 0, 'limit': 1000})
    
    
    if not all([restaurants_data, orders_data, users_data, couriers_data]):
        st.error("Impossible de charger toutes les donnees")
        return
    
    restaurants = restaurants_data
    orders = orders_data
    users = users_data
    couriers = couriers_data
    
    # Section 1: Vue d'ensemble
    render_overview_section(restaurants, orders, users, couriers)
    
    st.markdown("---")
    
    # Section 2: Évolution temporelle
    render_temporal_section(orders, period)
    
    st.markdown("---")
    
    # Section 3: Performance des restaurants
    render_restaurant_performance(restaurants, orders)
    
    st.markdown("---")
    
    # Section 4: Analyse des clients
    render_customer_analysis(users, orders)
    
    st.markdown("---")
    
    # Section 5: Performance des livreurs
    render_courier_performance(couriers, orders)


def render_overview_section(restaurants, orders, users, couriers):
    """Affiche la vue d'ensemble"""
    st.subheader("Vue d'ensemble")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Restaurants", len(restaurants))
    
    with col2:
        st.metric("Commandes", len(orders))
    
    with col3:
        clients = sum(1 for u in users if u.get('role') == 'client')
        st.metric("Clients", clients)
    
    with col4:
        st.metric("Livreurs", len(couriers))
    
    with col5:
        total_revenue = sum(o.get('total_price', 0) for o in orders if o.get('status') == 'delivered')
        st.metric("Revenus", format_currency(total_revenue))
    
    # Métriques secondaires
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_order = total_revenue / sum(1 for o in orders if o.get('status') == 'delivered') if orders else 0
        st.metric("Panier moyen", format_currency(avg_order))
    
    with col2:
        completion_rate = sum(1 for o in orders if o.get('status') == 'delivered') / len(orders) * 100 if orders else 0
        st.metric("Taux de completion", f"{completion_rate:.1f}%")
    
    with col3:
        cancellation_rate = sum(1 for o in orders if o.get('status') == 'cancelled') / len(orders) * 100 if orders else 0
        st.metric("Taux d'annulation", f"{cancellation_rate:.1f}%")
    
    with col4:
        active_restaurants = sum(1 for r in restaurants if r.get('is_open'))
        st.metric("Restaurants actifs", f"{active_restaurants}/{len(restaurants)}")


def render_temporal_section(orders, period):
    """Affiche l'évolution temporelle"""
    st.subheader("Evolution temporelle")
    
    # Déterminer le nombre de jours
    days_map = {
        "7 derniers jours": 7,
        "30 derniers jours": 30,
        "90 derniers jours": 90,
        "Annee en cours": 365
    }
    
    days = days_map.get(period, 30)
    
    # Préparer les données
    date_data = {}
    
    for i in range(days):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        date_data[date] = {
            'orders': 0,
            'revenue': 0,
            'new_customers': 0
        }
    
    # Remplir les données
    for order in orders:
        created_at = order.get('created_at', '')
        
        if created_at:
            date = created_at[:10]
            
            if date in date_data:
                date_data[date]['orders'] += 1
                
                if order.get('status') == 'delivered':
                    date_data[date]['revenue'] += order.get('total_price', 0)
    
    # Créer le DataFrame
    df_temporal = pd.DataFrame([
        {
            'Date': k,
            'Commandes': v['orders'],
            'Revenus': v['revenue']
        }
        for k, v in sorted(date_data.items())
    ])
    
    # Graphiques
    col1, col2 = st.columns(2)
    
    with col1:
        render_line_chart(
            df_temporal,
            'Date',
            'Commandes',
            'Evolution des commandes',
            color="#3498DB"
        )
    
    with col2:
        render_area_chart(
            df_temporal,
            'Date',
            'Revenus',
            'Evolution des revenus',
            color="#28B463"
        )


def render_restaurant_performance(restaurants, orders):
    """Affiche la performance des restaurants"""
    st.subheader("Performance des restaurants")
    
    # Calculer les métriques par restaurant
    restaurant_metrics = []
    
    for restaurant in restaurants:
        restaurant_id = restaurant.get('id')
        restaurant_name = restaurant.get('name', f'Restaurant {restaurant_id}')
        
        # Commandes
        restaurant_orders = [o for o in orders if o.get('restaurant_id') == restaurant_id]
        total_orders = len(restaurant_orders)
        
        # Revenus
        revenue = sum(o.get('total_price', 0) for o in restaurant_orders if o.get('status') == 'delivered')
        
        # Taux de complétion
        completion_rate = sum(1 for o in restaurant_orders if o.get('status') == 'delivered') / total_orders * 100 if total_orders > 0 else 0
        
        # Note
        avg_rating = restaurant.get('average_rating', 0)
        
        if total_orders > 0:
            restaurant_metrics.append({
                'Restaurant': restaurant_name,
                'Commandes': total_orders,
                'Revenus': revenue,
                'Taux completion': completion_rate,
                'Note': avg_rating
            })
    
    # Trier par revenus
    restaurant_metrics = sorted(restaurant_metrics, key=lambda x: x['Revenus'], reverse=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Top 10 par revenus**")
        
        top_revenue = restaurant_metrics[:10]
        
        if top_revenue:
            df = pd.DataFrame([
                {
                    'Restaurant': r['Restaurant'][:20],
                    'Revenus': r['Revenus']
                }
                for r in top_revenue
            ])
            
            render_bar_chart(
                df,
                'Restaurant',
                'Revenus',
                'Top 10 par revenus',
                color="#28B463"
            )
    
    with col2:
        st.markdown("**Top 10 par nombre de commandes**")
        
        top_orders = sorted(restaurant_metrics, key=lambda x: x['Commandes'], reverse=True)[:10]
        
        if top_orders:
            df = pd.DataFrame([
                {
                    'Restaurant': r['Restaurant'][:20],
                    'Commandes': r['Commandes']
                }
                for r in top_orders
            ])
            
            render_bar_chart(
                df,
                'Restaurant',
                'Commandes',
                'Top 10 par commandes',
                color="#3498DB"
            )
    
    st.markdown("---")
    
    # Tableau détaillé
    st.markdown("**Tableau detaille**")
    
    if restaurant_metrics:
        df_table = pd.DataFrame(restaurant_metrics)
        
        # Formater les colonnes
        df_table['Revenus'] = df_table['Revenus'].apply(lambda x: format_currency(x))
        df_table['Taux completion'] = df_table['Taux completion'].apply(lambda x: f"{x:.1f}%")
        df_table['Note'] = df_table['Note'].apply(lambda x: f"{x:.1f}/5")
        
        st.dataframe(df_table, use_container_width=True, hide_index=True)


def render_customer_analysis(users, orders):
    """Affiche l'analyse des clients"""
    st.subheader("Analyse des clients")
    
    clients = [u for u in users if u.get('role') == 'client']
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total clients", len(clients))
    
    with col2:
        # Clients actifs (ayant passé au moins une commande)
        active_clients = len(set(o.get('customer_id') for o in orders))
        st.metric("Clients actifs", active_clients)
    
    with col3:
        # Taux d'activation
        activation_rate = active_clients / len(clients) * 100 if clients else 0
        st.metric("Taux d'activation", f"{activation_rate:.1f}%")
    
    st.markdown("---")
    
    # Répartition des commandes par client
    customer_orders = {}
    
    for order in orders:
        customer_id = order.get('customer_id')
        
        if customer_id:
            customer_orders[customer_id] = customer_orders.get(customer_id, 0) + 1
    
    # Distribution
    distribution = {
        '1 commande': sum(1 for v in customer_orders.values() if v == 1),
        '2-5 commandes': sum(1 for v in customer_orders.values() if 2 <= v <= 5),
        '6-10 commandes': sum(1 for v in customer_orders.values() if 6 <= v <= 10),
        '11+ commandes': sum(1 for v in customer_orders.values() if v > 10)
    }
    
    col1, col2 = st.columns(2)
    
    with col1:
        df = pd.DataFrame([
            {'Categorie': k, 'Nombre': v}
            for k, v in distribution.items()
        ])
        
        render_pie_chart(
            df,
            'Categorie',
            'Nombre',
            'Repartition des clients par activite'
        )
    
    with col2:
        # Top clients
        top_customers = sorted(customer_orders.items(), key=lambda x: x[1], reverse=True)[:10]
        
        if top_customers:
            customer_names = []
            
            for customer_id, order_count in top_customers:
                user = next((u for u in users if u.get('id') == customer_id), None)
                
                if user:
                    name = user.get('full_name', f'Client {customer_id}')
                else:
                    name = f'Client {customer_id}'
                
                customer_names.append({'Client': name[:20], 'Commandes': order_count})
            
            df = pd.DataFrame(customer_names)
            
            render_bar_chart(
                df,
                'Client',
                'Commandes',
                'Top 10 clients les plus actifs',
                color="#9B59B6"
            )


def render_courier_performance(couriers, orders):
    """Affiche la performance des livreurs"""
    st.subheader("Performance des livreurs")
    
    # Métriques par livreur
    courier_metrics = []
    
    for courier in couriers:
        courier_id = courier.get('id')
        courier_name = f"{courier.get('first_name', '')} {courier.get('last_name', '')}"
        
        # Livraisons
        deliveries = sum(1 for o in orders if o.get('courier_id') == courier_id and o.get('status') == 'delivered')
        
        # Note
        avg_rating = courier.get('average_rating', 0)
        total_ratings = courier.get('total_ratings', 0)
        
        if deliveries > 0:
            courier_metrics.append({
                'Livreur': courier_name,
                'Livraisons': deliveries,
                'Note': avg_rating,
                'Avis': total_ratings
            })
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total livreurs", len(couriers))
    
    with col2:
        available = sum(1 for c in couriers if c.get('is_available'))
        st.metric("Disponibles", available)
    
    with col3:
        avg_rating = sum(c.get('average_rating', 0) for c in couriers) / len(couriers) if couriers else 0
        st.metric("Note moyenne", f"{avg_rating:.2f}/5")
    
    st.markdown("---")
    
    if courier_metrics:
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Top 10 par livraisons**")
            
            top_deliveries = sorted(courier_metrics, key=lambda x: x['Livraisons'], reverse=True)[:10]
            
            df = pd.DataFrame([
                {
                    'Livreur': c['Livreur'][:20],
                    'Livraisons': c['Livraisons']
                }
                for c in top_deliveries
            ])
            
            render_bar_chart(
                df,
                'Livreur',
                'Livraisons',
                'Top 10 par livraisons',
                color="#17A2B8"
            )
        
        with col2:
            st.markdown("**Top 10 par note**")
            
            top_rated = sorted(
                courier_metrics,
                key=lambda x: (x['Note'], x['Avis']),
                reverse=True
            )[:10]
            
            df = pd.DataFrame([
                {
                    'Livreur': c['Livreur'][:20],
                    'Note': c['Note']
                }
                for c in top_rated
            ])
            
            render_bar_chart(
                df,
                'Livreur',
                'Note',
                'Top 10 par note',
                color="#F39C12"
            )