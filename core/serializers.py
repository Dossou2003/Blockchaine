from rest_framework import serializers
from django.contrib.auth.models import User
from .models import MarketData, TradingPair, Notification
from users.models import UserProfile


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined']


class UserProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = UserProfile
        fields = '__all__'


class MarketDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = MarketData
        fields = '__all__'


class TradingPairSerializer(serializers.ModelSerializer):
    class Meta:
        model = TradingPair
        fields = '__all__'


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'


class DashboardDataSerializer(serializers.Serializer):
    """Sérialiseur pour les données du tableau de bord"""
    current_balance = serializers.DecimalField(max_digits=20, decimal_places=8)
    total_profit = serializers.DecimalField(max_digits=20, decimal_places=8)
    win_rate = serializers.FloatField()
    total_trades = serializers.IntegerField()
    open_positions = serializers.IntegerField()
    recent_trades = serializers.ListField()
    market_overview = serializers.ListField()
