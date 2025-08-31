from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class MarketData(models.Model):
    """Modèle pour stocker les données de marché en temps réel"""
    symbol = models.CharField(max_length=20, db_index=True)
    price = models.DecimalField(max_digits=20, decimal_places=8)
    volume = models.DecimalField(max_digits=20, decimal_places=8)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    source = models.CharField(max_length=50, default='binance')
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['symbol', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.symbol} - {self.price} @ {self.timestamp}"


class TradingPair(models.Model):
    """Modèle pour les paires de trading disponibles"""
    symbol = models.CharField(max_length=20, unique=True)
    base_asset = models.CharField(max_length=10)
    quote_asset = models.CharField(max_length=10)
    is_active = models.BooleanField(default=True)
    min_quantity = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    price_precision = models.IntegerField(default=8)
    quantity_precision = models.IntegerField(default=8)
    
    def __str__(self):
        return self.symbol


# UserProfile déplacé vers users/models.py pour éviter les conflits


class Notification(models.Model):
    """Modèle pour les notifications utilisateur"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(
        max_length=20,
        choices=[
            ('info', 'Information'),
            ('success', 'Succès'),
            ('warning', 'Avertissement'),
            ('error', 'Erreur'),
            ('trade', 'Trade'),
        ],
        default='info'
    )
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.username}"
