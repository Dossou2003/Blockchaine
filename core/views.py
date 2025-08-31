from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import MarketData, TradingPair, Notification
from users.models import UserProfile
from .serializers import (
    UserSerializer, UserProfileSerializer, MarketDataSerializer,
    TradingPairSerializer, NotificationSerializer, DashboardDataSerializer
)
from trading.models import Trade


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def profile(self, request):
        """Récupérer le profil de l'utilisateur connecté"""
        try:
            profile = request.user.profile
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data)
        except UserProfile.DoesNotExist:
            # Créer un profil si il n'existe pas
            profile = UserProfile.objects.create(user=request.user)
            serializer = UserProfileSerializer(profile)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=False, methods=['put', 'patch'])
    def update_profile(self, request):
        """Mettre à jour le profil utilisateur"""
        try:
            profile = request.user.profile
            serializer = UserProfileSerializer(profile, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except UserProfile.DoesNotExist:
            return Response(
                {"error": "Profil non trouvé"}, 
                status=status.HTTP_404_NOT_FOUND
            )


class MarketDataViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MarketData.objects.all()
    serializer_class = MarketDataSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = MarketData.objects.all()
        symbol = self.request.query_params.get('symbol', None)
        if symbol:
            queryset = queryset.filter(symbol=symbol)
        
        # Limiter aux 1000 dernières entrées par défaut
        limit = int(self.request.query_params.get('limit', 1000))
        return queryset[:limit]
    
    @action(detail=False, methods=['get'])
    def latest(self, request):
        """Récupérer les dernières données de marché"""
        symbol = request.query_params.get('symbol', 'BTCUSDT')
        latest_data = MarketData.objects.filter(symbol=symbol).order_by('-timestamp')[:100]
        serializer = self.get_serializer(latest_data, many=True)
        return Response(serializer.data)


class TradingPairViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TradingPair.objects.filter(is_active=True)
    serializer_class = TradingPairSerializer
    permission_classes = [permissions.IsAuthenticated]


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """Marquer une notification comme lue"""
        notification = self.get_object()
        notification.is_read = True
        notification.save()
        return Response({"status": "success"})
    
    @action(detail=False, methods=['post'])
    def mark_all_as_read(self, request):
        """Marquer toutes les notifications comme lues"""
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({"status": "success"})


class DashboardViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def data(self, request):
        """Récupérer toutes les données du tableau de bord"""
        user = request.user
        profile = user.profile
        
        # Calculer les statistiques
        total_trades = Trade.objects.filter(user=user).count()
        winning_trades = Trade.objects.filter(user=user, profit__gt=0).count()
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        # Calculer le profit total
        total_profit = Trade.objects.filter(user=user).aggregate(
            total=Sum('profit')
        )['total'] or 0
        
        # Positions ouvertes
        open_positions = Position.objects.filter(user=user).count()
        
        # Trades récents
        recent_trades = Trade.objects.filter(user=user).order_by('-created_at')[:5]
        recent_trades_data = []
        for trade in recent_trades:
            recent_trades_data.append({
                'id': trade.id,
                'symbol': trade.symbol,
                'type': trade.trade_type,
                'profit': float(trade.profit),
                'created_at': trade.created_at.isoformat(),
                'is_open': trade.is_open
            })
        
        # Aperçu du marché
        market_overview = []
        symbols = ['BTCUSDT', 'ETHUSDT', 'ADAUSDT']
        for symbol in symbols:
            latest_data = MarketData.objects.filter(symbol=symbol).order_by('-timestamp').first()
            if latest_data:
                market_overview.append({
                    'symbol': symbol,
                    'price': float(latest_data.price),
                    'volume': float(latest_data.volume),
                    'timestamp': latest_data.timestamp.isoformat()
                })
        
        data = {
            'current_balance': float(profile.current_balance),
            'total_profit': float(total_profit),
            'win_rate': round(win_rate, 2),
            'total_trades': total_trades,
            'open_positions': open_positions,
            'recent_trades': recent_trades_data,
            'market_overview': market_overview
        }
        
        serializer = DashboardDataSerializer(data)
        return Response(serializer.data)
