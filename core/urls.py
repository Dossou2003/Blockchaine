from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'users', views.UserViewSet)
router.register(r'market-data', views.MarketDataViewSet)
router.register(r'trading-pairs', views.TradingPairViewSet)
router.register(r'notifications', views.NotificationViewSet, basename='notification')
router.register(r'dashboard', views.DashboardViewSet, basename='dashboard')

urlpatterns = [
    # API endpoints
    path('', include(router.urls)),
]
