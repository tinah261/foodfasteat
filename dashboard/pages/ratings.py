"""
Page Ratings - Gestion des avis
"""
import streamlit as st
import pandas as pd
from services.api_client import APIClient
from utils.helpers import format_datetime


def render_ratings():
    """Affiche la page de gestion des avis"""
    st.title("Gestion des Avis")
    
    client = APIClient()
    
    # Tabs
    tab1, tab2 = st.tabs(["Avis Restaurants", "Avis Livreurs"])
    
    with tab1:
        render_restaurant_ratings(client)
    
    with tab2:
        render_courier_ratings(client)


def render_restaurant_ratings(client):
    """Affiche les avis des restaurants"""
    st.subheader("Avis des restaurants")
    
    # Sélectionner un restaurant
    restaurants_data = client.get('/api/restaurants/', params={'skip': 0, 'limit': 100})
    
    if not restaurants_data:
        st.error("Impossible de charger les restaurants")
        return
    
    restaurants = restaurants_data.get('items', [])
    
    restaurant_options = {r.get('name'): r.get('id') for r in restaurants}
    
    selected_name = st.selectbox("Selectionner un restaurant", list(restaurant_options.keys()))
    selected_id = restaurant_options[selected_name]
    
    # Récupérer les avis
    ratings_data = client.get(f'/api/ratings/restaurants/{selected_id}')
    
    if not ratings_data:
        st.info("Aucun avis pour ce restaurant")
        return
    
    ratings = ratings_data.get('items', [])
    
    # Afficher les avis
    for rating in ratings:
        with st.expander(f"Avis - {rating.get('overall_rating')}/5 - {format_datetime(rating.get('created_at'))}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"**Note globale:** {rating.get('overall_rating')}/5")
                st.markdown(f"**Restaurant:** {rating.get('restaurant_rating')}/5")
                st.markdown(f"**Qualite nourriture:** {rating.get('food_quality_rating')}/5")
            
            with col2:
                st.markdown(f"**Livreur:** {rating.get('courier_rating')}/5")
                st.markdown(f"**Temps livraison:** {rating.get('delivery_time_rating')}/5")
                st.markdown(f"**Emballage:** {rating.get('packaging_quality')}/5")
            
            if rating.get('comment'):
                st.markdown(f"**Commentaire:** {rating.get('comment')}")


def render_courier_ratings(client):
    """Affiche les avis des livreurs"""
    st.subheader("Avis des livreurs")
    
    # Sélectionner un livreur
    couriers_data = client.get('/api/couriers/', params={'skip': 0, 'limit': 100})
    
    if not couriers_data:
        st.error("Impossible de charger les livreurs")
        return
    
    couriers = couriers_data.get('items', [])
    
    courier_options = {
        f"{c.get('first_name')} {c.get('last_name')}": c.get('id')
        for c in couriers
    }
    
    selected_name = st.selectbox("Selectionner un livreur", list(courier_options.keys()))
    selected_id = courier_options[selected_name]
    
    # Récupérer les avis
    ratings_data = client.get(f'/api/ratings/couriers/{selected_id}')
    
    if not ratings_data:
        st.info("Aucun avis pour ce livreur")
        return
    
    ratings = ratings_data.get('items', [])
    
    # Afficher les avis
    for rating in ratings:
        with st.expander(f"Avis - {rating.get('courier_rating')}/5 - {format_datetime(rating.get('created_at'))}"):
            st.markdown(f"**Note:** {rating.get('courier_rating')}/5")
            
            if rating.get('courier_comment'):
                st.markdown(f"**Commentaire:** {rating.get('courier_comment')}")