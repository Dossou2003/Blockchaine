from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db import transaction
from .serializers import UserRegistrationSerializer, UserLoginSerializer, UserProfileSerializer
from .models import UserProfile
from core.models import Notification
from trading.models import Trade, Position, RiskManagement
import logging

logger = logging.getLogger(__name__)


class AuthViewSet(viewsets.ViewSet):
    """Vue pour l'authentification des utilisateurs"""
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['post'])
    def register(self, request):
        """Inscription d'un nouvel utilisateur"""
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    # Créer l'utilisateur
                    user = User.objects.create_user(
                        username=serializer.validated_data['username'],
                        email=serializer.validated_data['email'],
                        password=serializer.validated_data['password'],
                        first_name=serializer.validated_data.get('first_name', ''),
                        last_name=serializer.validated_data.get('last_name', '')
                    )
                    
                    # Créer le profil utilisateur
                    profile = UserProfile.objects.create(
                        user=user,
                        is_demo_mode=True,  # Mode démo par défaut
                        current_balance=10000.00,  # Solde de démonstration
                        initial_balance=10000.00,  # Solde initial
                        risk_tolerance=serializer.validated_data.get('risk_tolerance', 'medium')
                    )
                    
                    # Créer les paramètres de gestion des risques
                    RiskManagement.objects.create(
                        user=user,
                        max_position_size=serializer.validated_data.get('max_position_size', 5.00),
                        max_daily_loss=serializer.validated_data.get('max_daily_loss', 2.00),
                        max_drawdown=serializer.validated_data.get('max_drawdown', 10.00)
                    )
                    
                    # Créer une notification de bienvenue
                    Notification.objects.create(
                        user=user,
                        title="Bienvenue sur Trading AI Platform",
                        message="Votre compte a été créé avec succès. Vous commencez avec un solde de démonstration de 10,000$.",
                        notification_type="info"
                    )
                    
                    # Générer un token d'authentification
                    token, created = Token.objects.get_or_create(user=user)
                    
                    return Response({
                        "message": "Inscription réussie",
                        "user": {
                            "id": user.id,
                            "username": user.username,
                            "email": user.email,
                            "first_name": user.first_name,
                            "last_name": user.last_name
                        },
                        "profile": UserProfileSerializer(profile).data,
                        "token": token.key
                    }, status=status.HTTP_201_CREATED)
                    
            except Exception as e:
                logger.error(f"Erreur lors de l'inscription: {e}")
                return Response(
                    {"error": "Erreur lors de la création du compte"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        """Connexion utilisateur"""
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            password = serializer.validated_data['password']
            
            user = authenticate(username=username, password=password)
            
            if user:
                if user.is_active:
                    login(request, user)
                    
                    # Récupérer ou créer le token
                    token, created = Token.objects.get_or_create(user=user)
                    
                    # Récupérer le profil
                    try:
                        profile = user.profile
                    except UserProfile.DoesNotExist:
                        profile = UserProfile.objects.create(user=user)
                    
                    return Response({
                        "message": "Connexion réussie",
                        "user": {
                            "id": user.id,
                            "username": user.username,
                            "email": user.email,
                            "first_name": user.first_name,
                            "last_name": user.last_name
                        },
                        "profile": UserProfileSerializer(profile).data,
                        "token": token.key
                    })
                else:
                    return Response(
                        {"error": "Compte désactivé"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            else:
                return Response(
                    {"error": "Identifiants invalides"},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def logout(self, request):
        """Déconnexion utilisateur"""
        if request.user.is_authenticated:
            # Supprimer le token
            try:
                request.user.auth_token.delete()
            except:
                pass
            
            logout(request)
            
            return Response({"message": "Déconnexion réussie"})
        
        return Response(
            {"error": "Utilisateur non connecté"},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Récupérer les informations de l'utilisateur connecté"""
        if request.user.is_authenticated:
            try:
                profile = request.user.profile
                return Response({
                    "user": {
                        "id": request.user.id,
                        "username": request.user.username,
                        "email": request.user.email,
                        "first_name": request.user.first_name,
                        "last_name": request.user.last_name,
                        "date_joined": request.user.date_joined
                    },
                    "profile": UserProfileSerializer(profile).data
                })
            except UserProfile.DoesNotExist:
                return Response(
                    {"error": "Profil utilisateur non trouvé"},
                    status=status.HTTP_404_NOT_FOUND
                )
        
        return Response(
            {"error": "Utilisateur non connecté"},
            status=status.HTTP_401_UNAUTHORIZED
        )


class UserProfileViewSet(viewsets.ModelViewSet):
    """Vue pour la gestion des profils utilisateur"""
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return UserProfile.objects.filter(user=self.request.user)
    
    @action(detail=False, methods=['put', 'patch'])
    def update_profile(self, request):
        """Mettre à jour le profil utilisateur"""
        try:
            profile = request.user.profile
            serializer = self.get_serializer(profile, data=request.data, partial=True)
            
            if serializer.is_valid():
                serializer.save()
                return Response({
                    "message": "Profil mis à jour avec succès",
                    "profile": serializer.data
                })
            
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
        except UserProfile.DoesNotExist:
            return Response(
                {"error": "Profil non trouvé"},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['post'])
    def toggle_demo_mode(self, request):
        """Basculer entre le mode démo et réel"""
        try:
            profile = request.user.profile
            profile.is_demo_mode = not profile.is_demo_mode
            profile.save()
            
            mode_text = "démonstration" if profile.is_demo_mode else "réel"
            return Response({
                "message": f"Mode {mode_text} activé",
                "is_demo_mode": profile.is_demo_mode,
                "current_balance": float(profile.current_balance)
            })
            
        except UserProfile.DoesNotExist:
            return Response(
                {"error": "Profil non trouvé"},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['post'])
    def reset_demo_balance(self, request):
        """Réinitialiser le solde de démonstration"""
        try:
            profile = request.user.profile
            profile.demo_balance = 10000.00
            profile.save()
            
            # Fermer toutes les positions ouvertes
            open_trades = Trade.objects.filter(user=request.user, is_open=True)
            for trade in open_trades:
                trade.is_open = False
                trade.status = 'cancelled'
                trade.save()
            
            return Response({
                "message": "Solde de démonstration réinitialisé",
                "new_balance": float(profile.demo_balance)
            })
            
        except UserProfile.DoesNotExist:
            return Response(
                {"error": "Profil non trouvé"},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """Récupérer les statistiques de l'utilisateur"""
        try:
            profile = request.user.profile
            
            # Statistiques des trades
            total_trades = Trade.objects.filter(user=request.user).count()
            winning_trades = Trade.objects.filter(user=request.user, profit__gt=0).count()
            losing_trades = Trade.objects.filter(user=request.user, profit__lt=0).count()
            
            win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
            
            # Profit total
            total_profit = Trade.objects.filter(user=request.user).aggregate(
                total=sum('profit')
            )['total'] or 0
            
            # Positions ouvertes
            open_positions = Position.objects.filter(user=request.user).count()
            
            # Trades récents
            recent_trades = Trade.objects.filter(user=request.user).order_by('-created_at')[:5]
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
            
            statistics = {
                'profile': UserProfileSerializer(profile).data,
                'trading_stats': {
                    'total_trades': total_trades,
                    'winning_trades': winning_trades,
                    'losing_trades': losing_trades,
                    'win_rate': round(win_rate, 2),
                    'total_profit': float(total_profit),
                    'open_positions': open_positions
                },
                'recent_trades': recent_trades_data
            }
            
            return Response(statistics)
            
        except UserProfile.DoesNotExist:
            return Response(
                {"error": "Profil non trouvé"},
                status=status.HTTP_404_NOT_FOUND
            )
