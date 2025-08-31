from rest_framework import serializers
from .models import AIModel, AISignal, MarketAnalysis, PredictionAccuracy


class AIModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIModel
        fields = '__all__'


class AISignalSerializer(serializers.ModelSerializer):
    ai_model = AIModelSerializer(read_only=True)
    is_expired = serializers.ReadOnlyField()
    is_high_confidence = serializers.ReadOnlyField()
    
    class Meta:
        model = AISignal
        fields = '__all__'


class MarketAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = MarketAnalysis
        fields = '__all__'


class PredictionAccuracySerializer(serializers.ModelSerializer):
    ai_model = AIModelSerializer(read_only=True)
    
    class Meta:
        model = PredictionAccuracy
        fields = '__all__'


class SignalGenerationSerializer(serializers.Serializer):
    """Sérialiseur pour la génération de signaux"""
    symbol = serializers.CharField(max_length=20)
    timeframe = serializers.CharField(max_length=10, default='1h')
    include_technical_indicators = serializers.BooleanField(default=True)
    include_sentiment_analysis = serializers.BooleanField(default=True)
    prediction_horizon = serializers.IntegerField(default=24, min_value=1, max_value=168)


class SignalValidationSerializer(serializers.Serializer):
    """Sérialiseur pour la validation des signaux"""
    signal_id = serializers.IntegerField()
    actual_price_change = serializers.DecimalField(max_digits=10, decimal_places=4)
    validation_result = serializers.ChoiceField(choices=[
        ('correct', 'Correct'),
        ('incorrect', 'Incorrect'),
        ('partial', 'Partiel'),
    ])


class ModelTrainingSerializer(serializers.Serializer):
    """Sérialiseur pour l'entraînement des modèles"""
    model_name = serializers.CharField(max_length=100)
    model_type = serializers.ChoiceField(choices=[
        ('lstm', 'LSTM'),
        ('transformer', 'Transformer'),
        ('cnn', 'CNN'),
        ('ensemble', 'Ensemble'),
    ])
    symbols = serializers.ListField(child=serializers.CharField(max_length=20))
    training_period_days = serializers.IntegerField(default=365, min_value=30, max_value=1095)
    hyperparameters = serializers.JSONField(default=dict)


class MarketPredictionSerializer(serializers.Serializer):
    """Sérialiseur pour les prédictions de marché"""
    symbol = serializers.CharField(max_length=20)
    prediction_type = serializers.ChoiceField(choices=[
        ('price', 'Prix'),
        ('trend', 'Tendance'),
        ('volatility', 'Volatilité'),
        ('volume', 'Volume'),
    ])
    timeframe = serializers.CharField(max_length=10, default='1h')
    confidence_threshold = serializers.FloatField(default=0.7, min_value=0.1, max_value=1.0)
