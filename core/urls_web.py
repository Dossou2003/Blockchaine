"""
URLs pour l'interface web
"""
from django.urls import path
from . import views_web

urlpatterns = [
    # Pages principales
    path('home/', views_web.home_view, name='home'),
    path('dashboard/', views_web.dashboard_view, name='dashboard'),
    path('trading/', views_web.trading_view, name='trading_view'),
    path('ai-signals/', views_web.ai_signals_view, name='ai_signals'),
    path('profile/', views_web.profile_view, name='profile_view'),
    path('notifications/', views_web.notifications_view, name='notifications_view'),
    
    # Authentification
    path('login/', views_web.login_view, name='login'),
    path('register/', views_web.register_view, name='register'),
    path('logout/', views_web.logout_view, name='logout_view'),
    
    # Page de test
    path('test/', views_web.test_view, name='test'),
    
    # API endpoints pour l'interface web
    path('api/dashboard-data/', views_web.api_dashboard_data, name='api_dashboard_data'),
    path('api/ai-signals/', views_web.api_ai_signals, name='api_ai_signals'),
]
