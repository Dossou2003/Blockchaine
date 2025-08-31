from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Sum, Count, Q
from django.utils import timezone
from decimal import Decimal
from .models import Trade, Position, TradingSession, RiskManagement
from .serializers import (
    TradeSerializer, PositionSerializer, TradingSessionSerializer,
    RiskManagementSerializer, CreateTradeSerializer, CloseTradeSerializer,
    TradeHistorySerializer, PositionUpdateSerializer
)
from core.models import Notification
from users.models import UserProfile
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import json


class TradeViewSet(viewsets.ModelViewSet):
    """Vue pour la gestion des trades"""
    serializer_class = TradeSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Trade.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Créer un trade et mettre à jour le profil utilisateur"""
        trade = serializer.save(user=self.request.user)
        
        # Mettre à jour le profil utilisateur
        profile = self.request.user.profile
        if profile.is_demo_mode:
            # En mode démo, déduire le montant du trade
            trade_cost = trade.quantity * trade.entry_price
            profile.current_balance -= trade_cost
            profile.save()
        
        # Créer une notification
        Notification.objects.create(
            user=self.request.user,
            title="Nouveau Trade",
            message=f"Trade {trade.trade_type} {trade.symbol} créé @ {trade.entry_price}",
            notification_type="trade"
        )
        
        # Envoyer une mise à jour WebSocket
        self.send_trade_update(trade, "created")
    
    def perform_update(self, serializer):
        """Mettre à jour un trade"""
        trade = serializer.save()
        self.send_trade_update(trade, "updated")
    
    def perform_destroy(self, instance):
        """Supprimer un trade"""
        self.send_trade_update(instance, "deleted")
        instance.delete()
    
    @action(detail=True, methods=['post'])
    def close(self, request, pk=None):
        """Fermer un trade"""
        trade = self.get_object()
        
        if not trade.is_open:
            return Response(
                {"error": "Ce trade est déjà fermé"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = CloseTradeSerializer(data=request.data)
        if serializer.is_valid():
            exit_price = serializer.validated_data['exit_price']
            trade.close_trade(exit_price)
            
            # Mettre à jour le profil utilisateur
            profile = request.user.profile
            if profile.is_demo_mode:
                # En mode démo, ajouter le profit/pertes
                profile.current_balance += trade.profit
                profile.save()
            
            # Créer une notification
            profit_text = f"+{trade.profit}" if trade.profit > 0 else f"{trade.profit}"
            Notification.objects.create(
                user=request.user,
                title="Trade Fermé",
                message=f"Trade {trade.symbol} fermé avec un profit de {profit_text}",
                notification_type="trade"
            )
            
            # Envoyer une mise à jour WebSocket
            self.send_trade_update(trade, "closed")
            
            return Response(TradeSerializer(trade).data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def history(self, request):
        """Récupérer l'historique des trades avec statistiques"""
        trades = self.get_queryset().filter(is_open=False)
        
        # Calculer les statistiques
        total_trades = trades.count()
        winning_trades = trades.filter(profit__gt=0).count()
        losing_trades = trades.filter(profit__lt=0).count()
        
        total_profit = trades.aggregate(total=Sum('profit'))['total'] or Decimal('0')
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        # Moyennes
        winning_trades_data = trades.filter(profit__gt=0)
        losing_trades_data = trades.filter(profit__lt=0)
        
        average_profit = winning_trades_data.aggregate(avg=Sum('profit') / Count('id'))['avg'] or Decimal('0')
        average_loss = losing_trades_data.aggregate(avg=Sum('profit') / Count('id'))['avg'] or Decimal('0')
        
        data = {
            'trades': TradeSerializer(trades, many=True).data,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'total_profit': total_profit,
            'win_rate': round(win_rate, 2),
            'average_profit': average_profit,
            'average_loss': average_loss
        }
        
        serializer = TradeHistorySerializer(data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def open_positions(self, request):
        """Récupérer les positions ouvertes"""
        open_trades = self.get_queryset().filter(is_open=True)
        serializer = self.get_serializer(open_trades, many=True)
        return Response(serializer.data)
    
    def send_trade_update(self, trade, action):
        """Envoyer une mise à jour WebSocket"""
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"user_{trade.user.id}",
            {
                'type': 'trade_update',
                'trade_id': trade.id,
                'status': action,
                'profit': float(trade.profit),
                'timestamp': timezone.now().isoformat()
            }
        )


class PositionViewSet(viewsets.ModelViewSet):
    """Vue pour la gestion des positions"""
    serializer_class = PositionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Position.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['put', 'patch'])
    def update_risk(self, request, pk=None):
        """Mettre à jour les paramètres de risque d'une position"""
        position = self.get_object()
        serializer = PositionUpdateSerializer(data=request.data, partial=True)
        
        if serializer.is_valid():
            if 'stop_loss' in serializer.validated_data:
                position.stop_loss = serializer.validated_data['stop_loss']
            if 'take_profit' in serializer.validated_data:
                position.take_profit = serializer.validated_data['take_profit']
            
            position.save()
            return Response(PositionSerializer(position).data)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TradingSessionViewSet(viewsets.ModelViewSet):
    """Vue pour la gestion des sessions de trading"""
    serializer_class = TradingSessionSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return TradingSession.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        """Créer une nouvelle session de trading"""
        profile = self.request.user.profile
        serializer.save(
            user=self.request.user,
            initial_balance=profile.current_balance
        )
    
    @action(detail=True, methods=['post'])
    def end_session(self, request, pk=None):
        """Terminer une session de trading"""
        session = self.get_object()
        
        if session.end_time:
            return Response(
                {"error": "Cette session est déjà terminée"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Calculer les statistiques finales
        profile = request.user.profile
        final_balance = profile.current_balance
        
        # Compter les trades de la session
        session_trades = Trade.objects.filter(
            user=request.user,
            created_at__gte=session.start_time
        )
        
        session.trades_count = session_trades.count()
        session.winning_trades = session_trades.filter(profit__gt=0).count()
        session.end_session(final_balance)
        
        return Response(TradingSessionSerializer(session).data)


class RiskManagementViewSet(viewsets.ModelViewSet):
    """Vue pour la gestion des risques"""
    serializer_class = RiskManagementSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return RiskManagement.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    def perform_update(self, serializer):
        serializer.save(user=self.request.user)
