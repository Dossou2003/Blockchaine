from rest_framework import serializers
from .models import Trade, Position, TradingSession, RiskManagement


class TradeSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    duration = serializers.ReadOnlyField()
    
    class Meta:
        model = Trade
        fields = '__all__'
        read_only_fields = ['user', 'profit', 'profit_percentage', 'created_at', 'updated_at']


class PositionSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = Position
        fields = '__all__'
        read_only_fields = ['user', 'unrealized_pnl', 'unrealized_pnl_percentage', 'created_at', 'updated_at']


class TradingSessionSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    win_rate = serializers.ReadOnlyField()
    
    class Meta:
        model = TradingSession
        fields = '__all__'
        read_only_fields = ['user', 'session_profit', 'trades_count', 'winning_trades', 'start_time']


class RiskManagementSerializer(serializers.ModelSerializer):
    user = serializers.ReadOnlyField(source='user.username')
    
    class Meta:
        model = RiskManagement
        fields = '__all__'
        read_only_fields = ['user', 'created_at', 'updated_at']


class CreateTradeSerializer(serializers.ModelSerializer):
    """Sérialiseur pour créer un nouveau trade"""
    class Meta:
        model = Trade
        fields = ['symbol', 'trade_type', 'quantity', 'entry_price', 'stop_loss', 'take_profit', 'notes']
    
    def validate(self, data):
        """Validation personnalisée"""
        if data['quantity'] <= 0:
            raise serializers.ValidationError("La quantité doit être positive")
        
        if data['entry_price'] <= 0:
            raise serializers.ValidationError("Le prix d'entrée doit être positif")
        
        return data


class CloseTradeSerializer(serializers.Serializer):
    """Sérialiseur pour fermer un trade"""
    exit_price = serializers.DecimalField(max_digits=20, decimal_places=8)
    
    def validate_exit_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le prix de sortie doit être positif")
        return value


class TradeHistorySerializer(serializers.Serializer):
    """Sérialiseur pour l'historique des trades"""
    trades = TradeSerializer(many=True)
    total_trades = serializers.IntegerField()
    winning_trades = serializers.IntegerField()
    losing_trades = serializers.IntegerField()
    total_profit = serializers.DecimalField(max_digits=20, decimal_places=8)
    win_rate = serializers.FloatField()
    average_profit = serializers.DecimalField(max_digits=20, decimal_places=8)
    average_loss = serializers.DecimalField(max_digits=20, decimal_places=8)


class PositionUpdateSerializer(serializers.Serializer):
    """Sérialiseur pour mettre à jour une position"""
    stop_loss = serializers.DecimalField(max_digits=20, decimal_places=8, required=False)
    take_profit = serializers.DecimalField(max_digits=20, decimal_places=8, required=False)
    
    def validate(self, data):
        if 'stop_loss' in data and 'take_profit' in data:
            if data['stop_loss'] >= data['take_profit']:
                raise serializers.ValidationError("Le stop loss doit être inférieur au take profit")
        return data
