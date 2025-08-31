from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'trades', views.TradeViewSet, basename='trade')
router.register(r'positions', views.PositionViewSet, basename='position')
router.register(r'sessions', views.TradingSessionViewSet, basename='session')
router.register(r'risk', views.RiskManagementViewSet, basename='risk')

urlpatterns = [
    path('', include(router.urls)),
]
