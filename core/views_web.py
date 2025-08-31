from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Sum, Count
from .models import Notification
from users.models import UserProfile
from trading.models import Trade, Position
from ai_engine.models import AISignal
import json

def home_view(request):
    """Vue de la page d'accueil"""
    return render(request, 'home.html')

@login_required
def dashboard_view(request):
    """Vue du tableau de bord"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        # Créer le profil s'il n'existe pas
        profile = UserProfile.objects.create(
            user=request.user,
            is_demo_mode=True,
            current_balance=10000.00,
            initial_balance=10000.00
        )
    
    # Calculer les statistiques
    trades = Trade.objects.filter(user=request.user)
    total_trades = trades.count()
    winning_trades = trades.filter(profit__gt=0).count()
    losing_trades = trades.filter(profit__lt=0).count()
    
    win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
    
    total_profit = trades.aggregate(total=Sum('profit'))['total'] or 0
    open_positions = Position.objects.filter(user=request.user).count()
    
    # Signaux IA récents
    recent_signals = AISignal.objects.filter(is_validated=True).order_by('-created_at')[:5]
    
    context = {
        'profile': profile,
        'total_profit': total_profit,
        'win_rate': win_rate,
        'open_positions': open_positions,
        'recent_signals': recent_signals,
    }
    
    return render(request, 'dashboard.html', context)

@login_required
def trading_view(request):
    """Vue de la page de trading"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    positions = Position.objects.filter(user=request.user)
    
    context = {
        'profile': profile,
        'positions': positions,
    }
    
    return render(request, 'trading.html', context)

@login_required
def ai_signals_view(request):
    """Vue des signaux IA"""
    signals = AISignal.objects.filter(is_validated=True).order_by('-created_at')
    
    context = {
        'signals': signals,
    }
    
    return render(request, 'ai_signals.html', context)

@login_required
def profile_view(request):
    """Vue du profil utilisateur"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    context = {
        'profile': profile,
    }
    
    return render(request, 'users/profile.html', context)

@login_required
def notifications_view(request):
    """Vue des notifications"""
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'notifications': notifications,
    }
    
    return render(request, 'core/notifications.html', context)

def login_view(request):
    """Vue de connexion"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'auth/login.html')

def register_view(request):
    """Vue d'inscription"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'auth/register.html')

def logout_view(request):
    """Vue de déconnexion"""
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, 'Vous avez été déconnecté avec succès.')
    return redirect('home')

def test_view(request):
    """Vue de test simple pour diagnostiquer les problèmes de pages blanches"""
    return render(request, 'test.html')

# API endpoints pour le dashboard
def api_dashboard_data(request):
    """API pour récupérer les données du dashboard"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Non authentifié'}, status=401)
    
    try:
        profile = request.user.profile
        trades = Trade.objects.filter(user=request.user)
        
        data = {
            'current_balance': float(profile.current_balance),
            'total_profit': float(trades.aggregate(total=Sum('profit'))['total'] or 0),
            'win_rate': calculate_win_rate(trades),
            'open_positions': Position.objects.filter(user=request.user).count(),
            'recent_trades': list(trades.order_by('-created_at')[:5].values()),
            'market_overview': get_market_overview()
        }
        
        return JsonResponse(data)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def api_ai_signals(request):
    """API pour récupérer les signaux IA"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Non authentifié'}, status=401)
    
    signals = AISignal.objects.filter(is_validated=True).order_by('-created_at')[:10]
    
    signals_data = []
    for signal in signals:
        signals_data.append({
            'id': signal.id,
            'symbol': signal.symbol,
            'signal_type': signal.signal_type,
            'confidence': float(signal.confidence),
            'price': float(signal.price_at_signal),
            'created_at': signal.created_at.isoformat(),
            'is_validated': signal.is_validated
        })
    
    return JsonResponse({'signals': signals_data})

# Fonctions utilitaires
def calculate_win_rate(trades):
    """Calculer le taux de réussite"""
    total = trades.count()
    if total == 0:
        return 0
    
    winning = trades.filter(profit__gt=0).count()
    return round((winning / total) * 100, 1)

def get_market_overview():
    """Obtenir un aperçu du marché (simulation)"""
    return [
        {'symbol': 'BTC/USDT', 'price': '45000.00', 'volume': '2.5M'},
        {'symbol': 'ETH/USDT', 'price': '3200.00', 'volume': '1.8M'},
        {'symbol': 'ADA/USDT', 'price': '0.85', 'volume': '500K'},
    ]
