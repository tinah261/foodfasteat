"""
Page Menu Items - Gestion des articles du menu
"""
import streamlit as st
import pandas as pd
from services.api_client import APIClient
from utils.helpers import format_currency, format_datetime, truncate_text


def render_menu_items():
    """Affiche la page de gestion des articles du menu"""
    st.title("Gestion des Articles du Menu")
    
    client = APIClient()
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["Liste des articles", "Ajouter un article", "Statistiques"])
    
    with tab1:
        render_menu_items_list(client)
    
    with tab2:
        render_add_menu_item(client)
    
    with tab3:
        render_menu_items_stats(client)


def render_menu_items_list(client):
    """Affiche la liste des articles du menu"""
    st.subheader("Liste des articles du menu")
    
    # Filtres
    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
    
    with col1:
        search_query = st.text_input("Rechercher", placeholder="Nom de l'article...")
    
    with col2:
        # Récupérer la liste des restaurants pour le filtre
        restaurants_data = client.get('/api/restaurants/', {'limit': 100})
        restaurants = restaurants_data.get('items', []) if restaurants_data else []
        
        restaurant_options = ["Tous"] + [r.get('name', f"Restaurant {r.get('id')}") for r in restaurants]
        filter_restaurant = st.selectbox("Filtrer par restaurant", restaurant_options)
    
    with col3:
        filter_category = st.selectbox(
            "Filtrer par categorie",
            ["Tous", "Pizza", "Entree", "Plat principal", "Dessert", "Boisson", "Autre"]
        )
    
    with col4:
        if st.button("Rafraichir", use_container_width=True):
            st.rerun()
    
    # Récupérer les données
    with st.spinner("Chargement des articles..."):
        # Récupérer tous les items de menu de tous les restaurants
        all_items = []
        
        for restaurant in restaurants:
            restaurant_id = restaurant.get('id')
            menu_data = client.get(f'/api/menu/restaurants/{restaurant_id}/menu')
            
            if menu_data:
                items = menu_data.get('items', [])
                
                # Ajouter le nom du restaurant à chaque item
                for item in items:
                    item['restaurant_name'] = restaurant.get('name')
                    item['restaurant_id'] = restaurant_id
                
                all_items.extend(items)
    
    # Filtrer par restaurant
    if filter_restaurant != "Tous":
        all_items = [i for i in all_items if i.get('restaurant_name') == filter_restaurant]
    
    # Filtrer par recherche
    if search_query:
        search_lower = search_query.lower()
        all_items = [
            i for i in all_items
            if search_lower in i.get('name', '').lower()
            or search_lower in i.get('description', '').lower()
        ]
    
    # Filtrer par catégorie
    if filter_category != "Tous":
        all_items = [
            i for i in all_items
            if i.get('category', '').lower() == filter_category.lower()
        ]
    
    # Affichage
    st.caption(f"Total: {len(all_items)} article(s)")
    
    if not all_items:
        st.info("Aucun article trouve")
        return
    
    # Pagination
    items_per_page = 15
    total_pages = (len(all_items) - 1) // items_per_page + 1
    
    if 'menu_items_page' not in st.session_state:
        st.session_state.menu_items_page = 0
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("< Precedent") and st.session_state.menu_items_page > 0:
            st.session_state.menu_items_page -= 1
    
    with col2:
        st.markdown(f"<div style='text-align: center;'>Page {st.session_state.menu_items_page + 1} / {total_pages}</div>", unsafe_allow_html=True)
    
    with col3:
        if st.button("Suivant >") and st.session_state.menu_items_page < total_pages - 1:
            st.session_state.menu_items_page += 1
    
    # Articles de la page actuelle
    start_idx = st.session_state.menu_items_page * items_per_page
    end_idx = start_idx + items_per_page
    page_items = all_items[start_idx:end_idx]
    
    # Afficher les articles
    for item in page_items:
        is_available = item.get('is_available', False)
        
        with st.expander(f"{item.get('name', 'Unknown')} - {item.get('restaurant_name', 'N/A')}"):
            col1, col2, col3 = st.columns([2, 2, 1])
            
            with col1:
                st.markdown(f"**ID:** {item.get('id')}")
                st.markdown(f"**Nom:** {item.get('name', 'N/A')}")
                st.markdown(f"**Restaurant:** {item.get('restaurant_name', 'N/A')}")
                st.markdown(f"**Categorie:** {item.get('category', 'N/A')}")
                st.markdown(f"**Prix:** {format_currency(item.get('price', 0))}")
            
            with col2:
                description = item.get('description', 'Aucune description')
                st.markdown(f"**Description:** {truncate_text(description, 100)}")
                st.markdown(f"**Temps preparation:** {item.get('preparation_time', 0)} min")
                
                # Informations diététiques
                dietary_info = []
                if item.get('is_vegetarian'):
                    dietary_info.append("Vegetarien")
                if item.get('is_vegan'):
                    dietary_info.append("Vegan")
                if item.get('is_gluten_free'):
                    dietary_info.append("Sans gluten")
                if item.get('is_spicy'):
                    dietary_info.append("Epice")
                
                if dietary_info:
                    st.markdown(f"**Regimes:** {', '.join(dietary_info)}")
                
                status_color = "green" if is_available else "red"
                status_text = "Disponible" if is_available else "Indisponible"
                st.markdown(f"**Statut:** :{status_color}[{status_text}]")
            
            with col3:
                st.markdown("**Actions:**")
                
                # Toggle disponibilité
                toggle_text = "Rendre indisponible" if is_available else "Rendre disponible"
                
                if st.button(toggle_text, key=f"toggle_item_{item.get('id')}", use_container_width=True):
                    result = client.patch(
                        f"/api/menu/menu/{item.get('id')}/toggle-availability"
                    )
                    
                    if result:
                        st.success(f"Statut mis a jour")
                        st.rerun()
                    else:
                        st.error("Erreur lors de la mise a jour")
                
                # Modifier
                if st.button("Modifier", key=f"edit_item_{item.get('id')}", use_container_width=True):
                    st.session_state.edit_menu_item = item
                    st.session_state.show_edit_item_dialog = True
                
                # Supprimer
                if st.button("Supprimer", key=f"delete_item_{item.get('id')}", use_container_width=True, type="secondary"):
                    if st.session_state.get(f"confirm_delete_item_{item.get('id')}"):
                        result = client.delete(f"/api/menu/menu/{item.get('id')}")
                        
                        if result:
                            st.success("Article supprime")
                            st.rerun()
                        else:
                            st.error("Erreur lors de la suppression")
                    else:
                        st.session_state[f"confirm_delete_item_{item.get('id')}"] = True
                        st.warning("Cliquez a nouveau pour confirmer")


def render_add_menu_item(client):
    """Formulaire d'ajout d'article au menu"""
    st.subheader("Ajouter un nouvel article au menu")
    
    # Sélectionner le restaurant
    restaurants_data = client.get('/api/restaurants/', {'limit': 100})
    restaurants = restaurants_data.get('items', []) if restaurants_data else []
    
    if not restaurants:
        st.warning("Aucun restaurant disponible. Veuillez d'abord creer un restaurant.")
        return
    
    restaurant_options = {r.get('name', f"Restaurant {r.get('id')}"): r.get('id') for r in restaurants}
    
    selected_restaurant_name = st.selectbox("Selectionner le restaurant *", list(restaurant_options.keys()))
    selected_restaurant_id = restaurant_options[selected_restaurant_name]
    
    st.markdown("---")
    
    with st.form("add_menu_item_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Nom de l'article *", placeholder="Pizza Margherita")
            
            category = st.selectbox(
                "Categorie *",
                ["Pizza", "Entree", "Plat principal", "Dessert", "Boisson", "Autre"]
            )
            
            price = st.number_input(
                "Prix (EUR) *",
                min_value=0.0,
                value=10.0,
                step=0.5
            )
            
            preparation_time = st.number_input(
                "Temps de preparation (minutes) *",
                min_value=1,
                value=15,
                step=1
            )

            calories = st.number_input(
                "Calories",
                min_value=0,
                value=0,
                step=10
            )
        
        with col2:
            description = st.text_area("Description", placeholder="Delicieuse pizza avec sauce tomate...")
            
            st.markdown("**Informations dietetiques:**")
            
            is_vegetarian = st.checkbox("Vegetarien")
            is_vegan = st.checkbox("Vegan")
            is_gluten_free = st.checkbox("Sans gluten")
            is_spicy = st.checkbox("Epice")
        
        is_available = st.checkbox("Disponible a la vente", value=True)
        
        submitted = st.form_submit_button("Ajouter l'article", use_container_width=True)
        
        if submitted:
            if not all([name, category, price, preparation_time]):
                st.error("Veuillez remplir tous les champs obligatoires")
            else:
                data = {
                    'name': name,
                    'description': description if description else None,
                    'price': price,
                    'category': category,
                    'preparation_time': preparation_time,
                    'calories': calories if calories > 0 else None,
                    'is_vegetarian': is_vegetarian,
                    'is_vegan': is_vegan,
                    'is_gluten_free': is_gluten_free,
                    'is_spicy': is_spicy,
                    'is_available': is_available
                }
                
                result = client.post(f'/api/menu/restaurants/{selected_restaurant_id}/menu', data)
                
                if result:
                    st.success(f"Article '{name}' ajoute avec succes!")
                    st.balloons()
                else:
                    st.error("Erreur lors de l'ajout de l'article")


def render_menu_items_stats(client):
    """Affiche les statistiques des articles du menu"""
    st.subheader("Statistiques des articles du menu")
    
    with st.spinner("Chargement des statistiques..."):
        restaurants_data = client.get('/api/restaurants/', {'limit': 100})
        orders_data = client.get('/api/orders/', params={'skip': 0, 'limit': 1000})
    
    if not restaurants_data or not orders_data:
        st.error("Impossible de charger les donnees")
        return
    
    restaurants = restaurants_data.get('items', [])
    orders = orders_data.get('items', [])
    
    # Récupérer tous les items de menu
    all_items = []
    
    for restaurant in restaurants:
        restaurant_id = restaurant.get('id')
        menu_data = client.get(f'/api/menu/restaurants/{restaurant_id}/menu')
        
        if menu_data:
            items = menu_data.get('items', [])
            all_items.extend(items)
    
    # Métriques
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total articles", len(all_items))
    
    with col2:
        available = sum(1 for i in all_items if i.get('is_available'))
        st.metric("Disponibles", available)
    
    with col3:
        avg_price = sum(i.get('price', 0) for i in all_items) / len(all_items) if all_items else 0
        st.metric("Prix moyen", format_currency(avg_price))
    
    with col4:
        vegetarian = sum(1 for i in all_items if i.get('is_vegetarian'))
        st.metric("Vegetariens", vegetarian)
    
    st.markdown("---")
    
    # Graphiques
    from components.charts import render_pie_chart, render_bar_chart
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Repartition par categorie")
        
        category_counts = {}
        
        for item in all_items:
            category = item.get('category', 'Autre')
            category_counts[category] = category_counts.get(category, 0) + 1
        
        df = pd.DataFrame([
            {'Categorie': k, 'Nombre': v}
            for k, v in category_counts.items()
        ])
        
        render_pie_chart(df, 'Categorie', 'Nombre', 'Repartition par categorie')
    
    with col2:
        st.subheader("Articles par restaurant")
        
        restaurant_counts = {}
        
        for restaurant in restaurants:
            restaurant_id = restaurant.get('id')
            restaurant_name = restaurant.get('name', f'Restaurant {restaurant_id}')
            
            count = sum(1 for i in all_items if i.get('restaurant_id') == restaurant_id)
            
            if count > 0:
                restaurant_counts[restaurant_name] = count
        
        # Top 10
        top_restaurants = sorted(restaurant_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        if top_restaurants:
            df = pd.DataFrame([
                {'Restaurant': truncate_text(k, 20), 'Articles': v}
                for k, v in top_restaurants
            ])
            
            render_bar_chart(
                df,
                'Restaurant',
                'Articles',
                'Top 10 restaurants par nombre d\'articles',
                color="#F39C12"
            )
    
    st.markdown("---")
    
    # Articles les plus commandés
    st.subheader("Articles les plus commandes")
    
    # Compter les commandes par item
    item_counts = {}
    
    for order in orders:
        for order_item in order.get('items', []):
            item_name = order_item.get('name', 'Unknown')
            quantity = order_item.get('quantity', 0)
            
            item_counts[item_name] = item_counts.get(item_name, 0) + quantity
    
    # Top 10
    top_items = sorted(item_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    
    if top_items:
        df = pd.DataFrame([
            {
                'Article': k,
                'Quantite': v
            }
            for k, v in top_items
        ])
        
        render_bar_chart(
            df,
            'Article',
            'Quantite',
            'Top 10 des articles les plus commandes',
            color="#28B463"
        )
    else:
        st.info("Aucune donnee disponible")