"""
Composants de graphiques
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from typing import List, Dict, Any, Optional


def render_metric_card(
    label: str,
    value: Any,
    delta: Optional[Any] = None,
    icon: str = "",
    color: str = "#3498DB"
):
    """
    Affiche une carte métrique
    
    Args:
        label: Libellé de la métrique
        value: Valeur principale
        delta: Variation (optionnel)
        icon: Icône (optionnel)
        color: Couleur de fond
    """
    delta_str = f"<span style='color: #28B463; font-size: 0.9rem;'>+{delta}</span>" if delta else ""
    
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {color} 0%, {color}DD 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    ">
        <div style="font-size: 0.9rem; opacity: 0.9;">{icon} {label}</div>
        <div style="font-size: 2rem; font-weight: bold; margin: 0.5rem 0;">{value}</div>
        <div>{delta_str}</div>
    </div>
    """, unsafe_allow_html=True)


def render_line_chart(
    data: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str = "Graphique",
    x_label: str = "",
    y_label: str = "",
    color: str = "#3498DB"
):
    """
    Affiche un graphique en ligne
    
    Args:
        data: DataFrame avec les données
        x_col: Colonne pour l'axe X
        y_col: Colonne pour l'axe Y
        title: Titre du graphique
        x_label: Label axe X
        y_label: Label axe Y
        color: Couleur de la ligne
    """
    fig = px.line(
        data,
        x=x_col,
        y=y_col,
        title=title,
        labels={x_col: x_label, y_col: y_label}
    )
    
    fig.update_traces(line_color=color, line_width=3)
    
    fig.update_layout(
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12),
        title_font_size=16,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_bar_chart(
    data: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str = "Graphique",
    x_label: str = "",
    y_label: str = "",
    color: str = "#3498DB",
    orientation: str = 'v'
):
    """
    Affiche un graphique en barres
    
    Args:
        data: DataFrame avec les données
        x_col: Colonne pour l'axe X
        y_col: Colonne pour l'axe Y
        title: Titre du graphique
        x_label: Label axe X
        y_label: Label axe Y
        color: Couleur des barres
        orientation: 'v' (vertical) ou 'h' (horizontal)
    """
    fig = px.bar(
        data,
        x=x_col,
        y=y_col,
        title=title,
        labels={x_col: x_label, y_col: y_label},
        orientation=orientation
    )
    
    fig.update_traces(marker_color=color)
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12),
        title_font_size=16,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_pie_chart(
    data: pd.DataFrame,
    names_col: str,
    values_col: str,
    title: str = "Répartition",
    colors: Optional[List[str]] = None
):
    """
    Affiche un graphique camembert
    
    Args:
        data: DataFrame avec les données
        names_col: Colonne pour les labels
        values_col: Colonne pour les valeurs
        title: Titre du graphique
        colors: Liste de couleurs personnalisées
    """
    if colors is None:
        colors = ['#3498DB', '#E74C3C', '#F39C12', '#28B463', '#9B59B6', '#17A2B8']
    
    fig = px.pie(
        data,
        names=names_col,
        values=values_col,
        title=title,
        color_discrete_sequence=colors
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='%{label}<br>%{value}<br>%{percent}'
    )
    
    fig.update_layout(
        font=dict(size=12),
        title_font_size=16,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.2,
            xanchor="center",
            x=0.5
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_donut_chart(
    data: pd.DataFrame,
    names_col: str,
    values_col: str,
    title: str = "Répartition",
    colors: Optional[List[str]] = None
):
    """
    Affiche un graphique en donut
    
    Args:
        data: DataFrame avec les données
        names_col: Colonne pour les labels
        values_col: Colonne pour les valeurs
        title: Titre du graphique
        colors: Liste de couleurs personnalisées
    """
    if colors is None:
        colors = ['#3498DB', '#E74C3C', '#F39C12', '#28B463', '#9B59B6', '#17A2B8']
    
    fig = go.Figure(data=[go.Pie(
        labels=data[names_col],
        values=data[values_col],
        hole=.4,
        marker_colors=colors
    )])
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='%{label}<br>%{value}<br>%{percent}'
    )
    
    fig.update_layout(
        title=title,
        font=dict(size=12),
        title_font_size=16,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.2,
            xanchor="center",
            x=0.5
        )
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_heatmap(
    data: pd.DataFrame,
    title: str = "Carte de chaleur",
    color_scale: str = 'Blues'
):
    """
    Affiche une carte de chaleur
    
    Args:
        data: DataFrame avec les données (matrice)
        title: Titre du graphique
        color_scale: Échelle de couleurs
    """
    fig = px.imshow(
        data,
        title=title,
        color_continuous_scale=color_scale,
        aspect='auto'
    )
    
    fig.update_layout(
        font=dict(size=12),
        title_font_size=16
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_scatter_chart(
    data: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str = "Nuage de points",
    x_label: str = "",
    y_label: str = "",
    color: str = "#3498DB",
    size_col: Optional[str] = None
):
    """
    Affiche un graphique de dispersion
    
    Args:
        data: DataFrame avec les données
        x_col: Colonne pour l'axe X
        y_col: Colonne pour l'axe Y
        title: Titre du graphique
        x_label: Label axe X
        y_label: Label axe Y
        color: Couleur des points
        size_col: Colonne pour la taille des points (optionnel)
    """
    fig = px.scatter(
        data,
        x=x_col,
        y=y_col,
        title=title,
        labels={x_col: x_label, y_col: y_label},
        size=size_col if size_col else None
    )
    
    fig.update_traces(marker_color=color)
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12),
        title_font_size=16,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_area_chart(
    data: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str = "Graphique en aires",
    x_label: str = "",
    y_label: str = "",
    color: str = "#3498DB"
):
    """
    Affiche un graphique en aires
    
    Args:
        data: DataFrame avec les données
        x_col: Colonne pour l'axe X
        y_col: Colonne pour l'axe Y
        title: Titre du graphique
        x_label: Label axe X
        y_label: Label axe Y
        color: Couleur de l'aire
    """
    fig = px.area(
        data,
        x=x_col,
        y=y_col,
        title=title,
        labels={x_col: x_label, y_col: y_label}
    )
    
    fig.update_traces(fillcolor=color, line_color=color)
    
    fig.update_layout(
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12),
        title_font_size=16,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)