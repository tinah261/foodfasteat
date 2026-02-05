"""
Restaurant screens package
"""
from screens.restaurant.dashboard import RestaurantDashboardScreen
from screens.restaurant.menu_management import MenuManagementScreen
from screens.restaurant.orders_list import RestaurantOrdersListScreen
from screens.restaurant.order_detail import RestaurantOrderDetailScreen
from screens.restaurant.stats import RestaurantStatsScreen

__all__ = [
    'RestaurantDashboardScreen',
    'MenuManagementScreen',
    'RestaurantOrdersListScreen',
    'RestaurantOrderDetailScreen',
    'RestaurantStatsScreen'
]