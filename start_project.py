#!/usr/bin/env python3
"""
Script de démarrage pour Trading AI Platform
Ce script initialise et démarre la plateforme complète
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def print_banner():
    """Afficher la bannière du projet"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                    🚀 TRADING AI PLATFORM 🚀                ║
    ║                                                              ║
    ║        Plateforme de Trading Intelligente avec IA           ║
    ║                                                              ║
    ║  ✨ Signaux IA en temps réel                                ║
    ║  📊 Analyse technique avancée                               ║
    ║  🎯 Trading automatisé                                      ║
    ║  🔒 Gestion des risques                                     ║
    ╚══════════════════════════════════════════════════════════════╝
    """)

def check_python_version():
    """Vérifier la version de Python"""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ est requis. Version actuelle:", sys.version)
        sys.exit(1)
    print("✅ Version Python:", sys.version.split()[0])

def check_dependencies():
    """Vérifier les dépendances système"""
    print("\n🔍 Vérification des dépendances...")
    
    # Vérifier Redis
    try:
        import redis
        print("✅ Redis Python client disponible")
    except ImportError:
        print("❌ Redis Python client manquant")
        print("   Installez avec: pip install redis")
        return False
    
    # Vérifier Django
    try:
        import django
        print("✅ Django disponible")
    except ImportError:
        print("❌ Django manquant")
        print("   Installez avec: pip install -r requirements.txt")
        return False
    
    return True

def setup_environment():
    """Configurer l'environnement"""
    print("\n⚙️  Configuration de l'environnement...")
    
    # Créer le fichier .env s'il n'existe pas
    env_file = Path('.env')
    if not env_file.exists():
        print("📝 Création du fichier .env...")
        with open('.env', 'w') as f:
            f.write("""# Configuration Django
SECRET_KEY=django-insecure-trading-ai-platform-dev-key-change-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Base de données
DATABASE_URL=sqlite:///db.sqlite3

# Redis
REDIS_URL=redis://127.0.0.1:6379/0

# APIs de trading (optionnel pour le développement)
BINANCE_API_KEY=
BINANCE_SECRET_KEY=
ALPHA_VANTAGE_API_KEY=

# Configuration IA
AI_MODEL_PATH=./ai_models
AI_CONFIDENCE_THRESHOLD=0.7
""")
        print("✅ Fichier .env créé")
    else:
        print("✅ Fichier .env existe déjà")
    
    # Créer les répertoires nécessaires
    directories = ['logs', 'ai_models', 'static', 'media']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Répertoire {directory} créé/vérifié")

def install_requirements():
    """Installer les dépendances Python"""
    print("\n📦 Installation des dépendances...")
    
    if not Path('requirements.txt').exists():
        print("❌ Fichier requirements.txt manquant")
        return False
    
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=True)
        print("✅ Dépendances installées avec succès")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de l'installation: {e}")
        return False

def setup_database():
    """Configurer la base de données"""
    print("\n🗄️  Configuration de la base de données...")
    
    try:
        # Faire les migrations
        subprocess.run([sys.executable, 'manage.py', 'makemigrations'], 
                      check=True, capture_output=True)
        print("✅ Migrations créées")
        
        # Appliquer les migrations
        subprocess.run([sys.executable, 'manage.py', 'migrate'], 
                      check=True, capture_output=True)
        print("✅ Migrations appliquées")
        
        # Créer un superutilisateur si demandé
        create_superuser = input("\n🤔 Voulez-vous créer un superutilisateur? (y/n): ").lower().strip()
        if create_superuser in ['y', 'yes', 'o', 'oui']:
            subprocess.run([sys.executable, 'manage.py', 'createsuperuser'], 
                          check=True)
            print("✅ Superutilisateur créé")
        
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de la configuration de la base de données: {e}")
        return False

def check_redis():
    """Vérifier que Redis est en cours d'exécution"""
    print("\n🔍 Vérification de Redis...")
    
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("✅ Redis est en cours d'exécution")
        return True
    except Exception as e:
        print("❌ Redis n'est pas accessible")
        print("   Démarrez Redis avec: redis-server")
        print("   Ou installez Redis:")
        print("   - Windows: https://github.com/microsoftarchive/redis/releases")
        print("   - macOS: brew install redis")
        print("   - Linux: sudo apt-get install redis-server")
        return False

def start_services():
    """Démarrer les services"""
    print("\n🚀 Démarrage des services...")
    
    print("\n📋 Instructions de démarrage:")
    print("=" * 50)
    print("1. Terminal 1 - Serveur Django:")
    print("   python manage.py runserver")
    print()
    print("2. Terminal 2 - Worker Celery:")
    print("   celery -A trading_ai_platform worker -l info")
    print()
    print("3. Terminal 3 - Beat Celery (optionnel):")
    print("   celery -A trading_ai_platform beat -l info")
    print()
    print("4. Vérifiez que Redis est en cours d'exécution:")
    print("   redis-server")
    print("=" * 50)
    
    # Démarrer automatiquement le serveur Django
    start_django = input("\n🤔 Voulez-vous démarrer le serveur Django maintenant? (y/n): ").lower().strip()
    if start_django in ['y', 'yes', 'o', 'oui']:
        print("\n🌐 Démarrage du serveur Django...")
        print("   Accédez à: http://127.0.0.1:8000")
        print("   Appuyez sur Ctrl+C pour arrêter")
        try:
            subprocess.run([sys.executable, 'manage.py', 'runserver'])
        except KeyboardInterrupt:
            print("\n👋 Serveur arrêté")

def main():
    """Fonction principale"""
    print_banner()
    
    print("🎯 Initialisation de Trading AI Platform...")
    
    # Vérifications préliminaires
    check_python_version()
    
    if not check_dependencies():
        print("\n❌ Dépendances manquantes. Installation requise.")
        if not install_requirements():
            print("❌ Impossible d'installer les dépendances")
            sys.exit(1)
    
    # Configuration
    setup_environment()
    
    if not setup_database():
        print("❌ Impossible de configurer la base de données")
        sys.exit(1)
    
    if not check_redis():
        print("\n⚠️  Redis n'est pas accessible")
        print("   La plateforme peut ne pas fonctionner correctement")
    
    # Démarrage
    start_services()
    
    print("\n🎉 Trading AI Platform est prêt!")
    print("   Consultez le README.md pour plus d'informations")

if __name__ == "__main__":
    main()
