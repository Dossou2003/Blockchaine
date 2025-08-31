#!/usr/bin/env python3
"""
Script de test pour la Trading AI Platform
Vérifie que tous les composants fonctionnent correctement
"""

import os
import sys
import django
from pathlib import Path

# Configuration Django
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'trading_ai_platform.settings')

def test_django_setup():
    """Test de la configuration Django"""
    print("🔧 Test de la configuration Django...")
    try:
        django.setup()
        print("✅ Django configuré avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur Django: {e}")
        return False

def test_imports():
    """Test des imports des apps"""
    print("\n📦 Test des imports des applications...")
    
    apps_to_test = [
        'core',
        'trading', 
        'ai_engine',
        'users'
    ]
    
    success = True
    for app in apps_to_test:
        try:
            __import__(app)
            print(f"✅ {app} importé avec succès")
        except ImportError as e:
            print(f"❌ Erreur import {app}: {e}")
            success = False
    
    return success

def test_models():
    """Test des modèles Django"""
    print("\n🗄️ Test des modèles...")
    
    try:
        from django.contrib.auth.models import User
        from core.models import MarketData, TradingPair, UserProfile, Notification
        from trading.models import Trade, Position, TradingSession, RiskManagement
        from ai_engine.models import AIModel, AISignal, MarketAnalysis, PredictionAccuracy
        
        print("✅ Tous les modèles importés avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur modèles: {e}")
        return False

def test_views():
    """Test des vues"""
    print("\n👁️ Test des vues...")
    
    try:
        from core.views import UserViewSet, MarketDataViewSet, TradingPairViewSet
        from trading.views import TradeViewSet, PositionViewSet
        from ai_engine.views import AIModelViewSet, AISignalViewSet
        from users.views import AuthView, UserProfileView
        
        print("✅ Toutes les vues importées avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur vues: {e}")
        return False

def test_serializers():
    """Test des sérialiseurs"""
    print("\n🔄 Test des sérialiseurs...")
    
    try:
        from core.serializers import UserSerializer, MarketDataSerializer
        from trading.serializers import TradeSerializer, PositionSerializer
        from ai_engine.serializers import AIModelSerializer, AISignalSerializer
        from users.serializers import UserProfileSerializer
        
        print("✅ Tous les sérialiseurs importés avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur sérialiseurs: {e}")
        return False

def test_admin():
    """Test de l'admin Django"""
    print("\n⚙️ Test de l'admin Django...")
    
    try:
        from core.admin import UserAdmin
        from trading.admin import TradeAdmin, PositionAdmin
        from ai_engine.admin import AIModelAdmin, AISignalAdmin
        from users.admin import UserProfileAdmin
        
        print("✅ Tous les admins importés avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur admin: {e}")
        return False

def test_tasks():
    """Test des tâches Celery"""
    print("\n⚡ Test des tâches Celery...")
    
    try:
        from core.tasks import cleanup_old_market_data, health_check
        from trading.tasks import close_expired_positions, update_position_pnl
        from ai_engine.tasks import generate_ai_signals, train_ai_model
        
        print("✅ Toutes les tâches importées avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur tâches: {e}")
        return False

def test_ai_models():
    """Test des modèles IA"""
    print("\n🤖 Test des modèles IA...")
    
    try:
        from ai_engine.ai_models import TechnicalIndicators, LSTMModel, TradingSignalGenerator
        
        print("✅ Tous les modèles IA importés avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur modèles IA: {e}")
        return False

def test_consumers():
    """Test des consumers WebSocket"""
    print("\n🔌 Test des consumers WebSocket...")
    
    try:
        from core.consumers import TradingConsumer, MarketDataConsumer
        
        print("✅ Tous les consumers importés avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur consumers: {e}")
        return False

def test_urls():
    """Test des URLs"""
    print("\n🔗 Test des URLs...")
    
    try:
        from django.urls import reverse
        from core.urls import router as core_router
        from trading.urls import router as trading_router
        from ai_engine.urls import router as ai_router
        from users.urls import router as users_router
        
        print("✅ Toutes les URLs configurées avec succès")
        return True
    except Exception as e:
        print(f"❌ Erreur URLs: {e}")
        return False

def test_settings():
    """Test des paramètres Django"""
    print("\n⚙️ Test des paramètres Django...")
    
    try:
        from django.conf import settings
        
        # Vérifier les apps installées
        required_apps = ['core', 'trading', 'ai_engine', 'users']
        for app in required_apps:
            if app not in settings.INSTALLED_APPS:
                print(f"❌ App {app} manquante dans INSTALLED_APPS")
                return False
        
        # Vérifier la base de données
        if not hasattr(settings, 'DATABASES'):
            print("❌ Configuration de base de données manquante")
            return False
        
        # Vérifier Redis
        if not hasattr(settings, 'CHANNEL_LAYERS'):
            print("❌ Configuration des channels manquante")
            return False
        
        print("✅ Tous les paramètres configurés correctement")
        return True
    except Exception as e:
        print(f"❌ Erreur paramètres: {e}")
        return False

def test_templates():
    """Test des templates"""
    print("\n🎨 Test des templates...")
    
    template_files = [
        'templates/base.html',
        'templates/dashboard.html',
        'templates/trading.html',
        'templates/ai_signals.html',
        'templates/profile.html',
        'templates/notifications.html',
        'templates/auth/login.html',
        'templates/auth/register.html',
        'templates/home.html'
    ]
    
    success = True
    for template in template_files:
        if os.path.exists(template):
            print(f"✅ {template} existe")
        else:
            print(f"❌ {template} manquant")
            success = False
    
    return success

def test_documentation():
    """Test de la documentation"""
    print("\n📚 Test de la documentation...")
    
    doc_files = [
        'docs/user-guide.md',
        'docs/developer-guide.md',
        'docs/api-reference.md',
        'README.md'
    ]
    
    success = True
    for doc in doc_files:
        if os.path.exists(doc):
            print(f"✅ {doc} existe")
        else:
            print(f"❌ {doc} manquant")
            success = False
    
    return success

def test_requirements():
    """Test des dépendances"""
    print("\n📋 Test des dépendances...")
    
    if os.path.exists('requirements.txt'):
        print("✅ requirements.txt existe")
        
        # Vérifier les dépendances critiques
        critical_deps = [
            'Django>=4.2',
            'djangorestframework',
            'channels',
            'celery',
            'tensorflow',
            'pandas',
            'numpy'
        ]
        
        with open('requirements.txt', 'r') as f:
            content = f.read()
        
        missing_deps = []
        for dep in critical_deps:
            if dep.split('>=')[0].lower() not in content.lower():
                missing_deps.append(dep)
        
        if missing_deps:
            print(f"❌ Dépendances manquantes: {', '.join(missing_deps)}")
            return False
        else:
            print("✅ Toutes les dépendances critiques présentes")
            return True
    else:
        print("❌ requirements.txt manquant")
        return False

def run_all_tests():
    """Exécuter tous les tests"""
    print("🚀 Démarrage des tests de la Trading AI Platform\n")
    
    tests = [
        test_django_setup,
        test_imports,
        test_models,
        test_views,
        test_serializers,
        test_admin,
        test_tasks,
        test_ai_models,
        test_consumers,
        test_urls,
        test_settings,
        test_templates,
        test_documentation,
        test_requirements
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Erreur lors du test {test.__name__}: {e}")
            results.append(False)
    
    # Résumé
    print("\n" + "="*50)
    print("📊 RÉSUMÉ DES TESTS")
    print("="*50)
    
    passed = sum(results)
    total = len(results)
    
    print(f"✅ Tests réussis: {passed}/{total}")
    print(f"❌ Tests échoués: {total - passed}/{total}")
    
    if passed == total:
        print("\n🎉 Tous les tests sont passés ! La plateforme est prête.")
        return True
    else:
        print(f"\n⚠️ {total - passed} test(s) ont échoué. Vérifiez les erreurs ci-dessus.")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
