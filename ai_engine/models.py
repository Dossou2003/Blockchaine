from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class AIModel(models.Model):
    """Modèle pour stocker les modèles IA entraînés"""
    MODEL_TYPES = [
        ('lstm', 'LSTM'),
        ('transformer', 'Transformer'),
        ('cnn', 'CNN'),
        ('ensemble', 'Ensemble'),
    ]
    
    name = models.CharField(max_length=100, unique=True)
    model_type = models.CharField(max_length=20, choices=MODEL_TYPES)
    version = models.CharField(max_length=20, default='1.0.0')
    file_path = models.CharField(max_length=500)
    accuracy = models.FloatField(default=0.0)
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} v{self.version} ({self.model_type})"


class AISignal(models.Model):
    """Modèle pour stocker les signaux IA générés"""
    SIGNAL_TYPES = [
        ('buy', 'Acheter'),
        ('sell', 'Vendre'),
        ('hold', 'Attendre'),
    ]
    
    CONFIDENCE_LEVELS = [
        ('low', 'Faible'),
        ('medium', 'Moyen'),
        ('high', 'Élevé'),
    ]
    
    symbol = models.CharField(max_length=20, db_index=True)
    signal_type = models.CharField(max_length=4, choices=SIGNAL_TYPES)
    confidence = models.DecimalField(max_digits=5, decimal_places=4)
    confidence_level = models.CharField(max_length=10, choices=CONFIDENCE_LEVELS)
    price_at_signal = models.DecimalField(max_digits=20, decimal_places=8)
    ai_model = models.ForeignKey(AIModel, on_delete=models.CASCADE, null=True, blank=True)
    
    # Métadonnées du signal
    technical_indicators = models.JSONField(default=dict)
    market_conditions = models.JSONField(default=dict)
    prediction_horizon = models.IntegerField(default=24)  # heures
    
    # Validation du signal
    is_validated = models.BooleanField(default=False)
    validation_result = models.CharField(max_length=20, null=True, blank=True)
    actual_price_change = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    expires_at = models.DateTimeField()
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['symbol', 'created_at']),
            models.Index(fields=['signal_type', 'confidence']),
        ]
    
    def __str__(self):
        return f"{self.symbol} {self.signal_type} ({self.confidence:.2%})"
    
    def save(self, *args, **kwargs):
        """Définir automatiquement le niveau de confiance et la date d'expiration"""
        if not self.confidence_level:
            if self.confidence >= 0.8:
                self.confidence_level = 'high'
            elif self.confidence >= 0.6:
                self.confidence_level = 'medium'
            else:
                self.confidence_level = 'low'
        
        if not self.expires_at:
            self.expires_at = timezone.now() + timezone.timedelta(hours=self.prediction_horizon)
        
        super().save(*args, **kwargs)
    
    @property
    def is_expired(self):
        """Vérifier si le signal a expiré"""
        return timezone.now() > self.expires_at
    
    @property
    def is_high_confidence(self):
        """Vérifier si le signal a une confiance élevée"""
        return self.confidence >= 0.7


class MarketAnalysis(models.Model):
    """Modèle pour stocker les analyses de marché"""
    symbol = models.CharField(max_length=20, db_index=True)
    timestamp = models.DateTimeField(default=timezone.now, db_index=True)
    
    # Indicateurs techniques
    rsi = models.FloatField(null=True, blank=True)
    macd = models.FloatField(null=True, blank=True)
    macd_signal = models.FloatField(null=True, blank=True)
    macd_histogram = models.FloatField(null=True, blank=True)
    bollinger_upper = models.FloatField(null=True, blank=True)
    bollinger_middle = models.FloatField(null=True, blank=True)
    bollinger_lower = models.FloatField(null=True, blank=True)
    ema_20 = models.FloatField(null=True, blank=True)
    ema_50 = models.FloatField(null=True, blank=True)
    sma_200 = models.FloatField(null=True, blank=True)
    
    # Données de prix
    open_price = models.DecimalField(max_digits=20, decimal_places=8)
    high_price = models.DecimalField(max_digits=20, decimal_places=8)
    low_price = models.DecimalField(max_digits=20, decimal_places=8)
    close_price = models.DecimalField(max_digits=20, decimal_places=8)
    volume = models.DecimalField(max_digits=20, decimal_places=8)
    
    # Patterns détectés
    detected_patterns = models.JSONField(default=list)
    trend_direction = models.CharField(max_length=10, choices=[
        ('bullish', 'Haussière'),
        ('bearish', 'Baissière'),
        ('sideways', 'Latérale'),
    ], null=True, blank=True)
    
    # Sentiment IA
    ai_sentiment = models.CharField(max_length=10, choices=[
        ('positive', 'Positif'),
        ('negative', 'Négatif'),
        ('neutral', 'Neutre'),
    ], null=True, blank=True)
    sentiment_score = models.FloatField(null=True, blank=True)
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['symbol', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.symbol} - {self.timestamp}"


class PredictionAccuracy(models.Model):
    """Modèle pour suivre la précision des prédictions IA"""
    ai_model = models.ForeignKey(AIModel, on_delete=models.CASCADE)
    symbol = models.CharField(max_length=20)
    period_start = models.DateTimeField()
    period_end = models.DateTimeField()
    
    # Métriques de précision
    total_predictions = models.IntegerField(default=0)
    correct_predictions = models.IntegerField(default=0)
    accuracy_rate = models.FloatField(default=0.0)
    
    # Métriques détaillées
    buy_accuracy = models.FloatField(default=0.0)
    sell_accuracy = models.FloatField(default=0.0)
    hold_accuracy = models.FloatField(default=0.0)
    
    # Performance financière
    total_return = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    sharpe_ratio = models.FloatField(default=0.0)
    max_drawdown = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['ai_model', 'symbol', 'period_start', 'period_end']
    
    def __str__(self):
        return f"{self.ai_model.name} - {self.symbol} ({self.period_start.date()})"
    
    def calculate_accuracy(self):
        """Calculer le taux de précision"""
        if self.total_predictions > 0:
            self.accuracy_rate = (self.correct_predictions / self.total_predictions) * 100
            self.save()
