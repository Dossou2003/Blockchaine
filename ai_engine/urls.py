from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'models', views.AIModelViewSet)
router.register(r'signals', views.AISignalViewSet)
router.register(r'analysis', views.MarketAnalysisViewSet)
router.register(r'accuracy', views.PredictionAccuracyViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
