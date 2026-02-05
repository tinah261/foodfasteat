"""
Configuration de l'application web admin
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Backend
API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:8000')

# Session
SESSION_TIMEOUT = 3600  # 1 heure

# Pagination
ITEMS_PER_PAGE = 20

# App
APP_TITLE = "Food Delivery Admin"
APP_ICON = ""

# Couleurs du thème
COLORS = {
    'primary': '#2E86C1',
    'success': '#28B463',
    'warning': '#F39C12',
    'danger': '#E74C3C',
    'info': '#3498DB'
}