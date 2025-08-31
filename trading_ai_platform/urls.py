"""
URL configuration for trading_ai_platform project.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API endpoints
    path('api/', include('core.urls')),
    path('api/trading/', include('trading.urls')),
    path('api/ai/', include('ai_engine.urls')),
    path('api/users/', include('users.urls')),
    
    # Web interface
    path('', include('core.urls_web')),
    
    # Redirect root to home
    path('', RedirectView.as_view(url='/home/', permanent=False)),
]

# Serve static and media files in development
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
