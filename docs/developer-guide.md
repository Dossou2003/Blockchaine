# Guide Développeur - Trading AI Platform

## Table des matières
1. [Architecture](#architecture)
2. [Installation](#installation)
3. [Structure du projet](#structure-du-projet)
4. [API Reference](#api-reference)
5. [Développement](#développement)
6. [Déploiement](#déploiement)
7. [Tests](#tests)

## Architecture

### Vue d'ensemble
La plateforme utilise une architecture Django moderne avec :
- **Backend** : Django 4.2 + Django REST Framework
- **Base de données** : SQLite (dev) / PostgreSQL (prod)
- **Temps réel** : Django Channels + WebSockets
- **Tâches asynchrones** : Celery + Redis
- **Frontend** : HTML5 + Tailwind CSS + Chart.js

### Composants principaux

#### Core App
- Gestion des utilisateurs et profils
- Données de marché et paires de trading
- Système de notifications
- WebSocket consumers

#### Trading App
- Exécution des trades
- Gestion des positions
- Sessions de trading
- Gestion des risques

#### AI Engine App
- Modèles LSTM et Transformers
- Génération de signaux
- Analyse de marché
- Évaluation des performances

#### Users App
- Authentification et autorisation
- Gestion des profils utilisateur
- Sécurité et sessions

### Flux de données

```
Market Data → AI Engine → Signal Generation → Trading Engine → Position Management
     ↓              ↓            ↓              ↓              ↓
  WebSocket    Model Training  Validation   Execution     PnL Update
     ↓              ↓            ↓              ↓              ↓
  Real-time    Performance     Database     Risk Check    Dashboard
```

## Installation

### Prérequis
- Python 3.9+
- Redis 6.0+
- Node.js 16+ (pour Tailwind CSS)
- Git

### Installation locale

```bash
# Cloner le projet
git clone https://github.com/your-org/trading-ai-platform.git
cd trading-ai-platform

# Créer l'environnement virtuel
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Installer les dépendances
pip install -r requirements.txt

# Configurer l'environnement
cp env_example.txt .env
# Éditer .env avec vos paramètres

# Migrations de base de données
python manage.py migrate

# Créer un superuser
python manage.py createsuperuser

# Lancer Redis
redis-server

# Lancer Celery (nouveau terminal)
celery -A trading_ai_platform worker -l info

# Lancer Celery Beat (nouveau terminal)
celery -A trading_ai_platform beat -l info

# Lancer le serveur Django
python manage.py runserver
```

### Variables d'environnement

```bash
# Django
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Base de données
DATABASE_URL=sqlite:///db.sqlite3

# Redis
REDIS_URL=redis://localhost:6379

# APIs externes
BINANCE_API_KEY=your-binance-key
BINANCE_SECRET_KEY=your-binance-secret
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-key

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

## Structure du projet

```
trading_ai_platform/
├── core/                    # App principal
│   ├── models.py           # Modèles de base
│   ├── views.py            # API views
│   ├── views_web.py        # Web views
│   ├── consumers.py        # WebSocket consumers
│   ├── tasks.py            # Tâches Celery
│   └── admin.py            # Admin Django
├── trading/                 # App trading
│   ├── models.py           # Modèles trading
│   ├── views.py            # API trading
│   ├── tasks.py            # Tâches trading
│   └── admin.py            # Admin trading
├── ai_engine/              # App IA
│   ├── models.py           # Modèles IA
│   ├── ai_models.py        # Logique IA
│   ├── views.py            # API IA
│   ├── tasks.py            # Tâches IA
│   └── admin.py            # Admin IA
├── users/                   # App utilisateurs
│   ├── models.py           # Modèles utilisateurs
│   ├── views.py            # API utilisateurs
│   └── admin.py            # Admin utilisateurs
├── templates/               # Templates HTML
│   ├── base.html           # Template de base
│   ├── dashboard.html      # Dashboard principal
│   ├── trading.html        # Interface trading
│   └── auth/               # Templates d'authentification
├── static/                  # Fichiers statiques
├── docs/                    # Documentation
├── manage.py                # Script Django
├── requirements.txt         # Dépendances Python
└── README.md               # Documentation principale
```

## API Reference

### Endpoints principaux

#### Core API
```
GET    /api/users/                    # Liste des utilisateurs
POST   /api/users/                    # Créer un utilisateur
GET    /api/users/{id}/               # Détails utilisateur
PUT    /api/users/{id}/               # Modifier utilisateur
DELETE /api/users/{id}/               # Supprimer utilisateur

GET    /api/market-data/              # Données de marché
POST   /api/market-data/              # Créer données de marché
GET    /api/market-data/{id}/         # Détails données de marché

GET    /api/trading-pairs/            # Paires de trading
POST   /api/trading-pairs/            # Créer paire de trading
GET    /api/trading-pairs/{id}/       # Détails paire de trading

GET    /api/notifications/            # Notifications utilisateur
POST   /api/notifications/            # Créer notification
GET    /api/notifications/{id}/       # Détails notification

GET    /api/dashboard/                # Données dashboard
```

#### Trading API
```
GET    /api/trading/trades/           # Liste des trades
POST   /api/trading/trades/           # Créer un trade
GET    /api/trading/trades/{id}/      # Détails d'un trade
PUT    /api/trading/trades/{id}/      # Modifier un trade
DELETE /api/trading/trades/{id}/      # Supprimer un trade

GET    /api/trading/positions/        # Positions ouvertes
POST   /api/trading/positions/        # Créer une position
GET    /api/trading/positions/{id}/   # Détails d'une position
PUT    /api/trading/positions/{id}/   # Modifier une position
DELETE /api/trading/positions/{id}/   # Fermer une position

GET    /api/trading/sessions/         # Sessions de trading
POST   /api/trading/sessions/         # Créer une session
GET    /api/trading/sessions/{id}/    # Détails d'une session
```

#### AI Engine API
```
GET    /api/ai/models/                # Modèles IA
POST   /api/ai/models/                # Créer un modèle
GET    /api/ai/models/{id}/           # Détails d'un modèle
PUT    /api/ai/models/{id}/           # Modifier un modèle
DELETE /api/ai/models/{id}/           # Supprimer un modèle

GET    /api/ai/signals/               # Signaux IA
POST   /api/ai/signals/               # Créer un signal
GET    /api/ai/signals/{id}/          # Détails d'un signal
PUT    /api/ai/signals/{id}/          # Modifier un signal

GET    /api/ai/analysis/              # Analyses de marché
POST   /api/ai/analysis/              # Créer une analyse
GET    /api/ai/analysis/{id}/         # Détails d'une analyse
```

#### Users API
```
POST   /api/users/auth/login/         # Connexion utilisateur
POST   /api/users/auth/logout/        # Déconnexion utilisateur
POST   /api/users/auth/register/      # Inscription utilisateur

GET    /api/users/profile/            # Profil utilisateur
PUT    /api/users/profile/            # Modifier le profil
```

### WebSocket Endpoints

```python
# core/routing.py
websocket_urlpatterns = [
    path('ws/trading/', TradingConsumer.as_asgi()),
    path('ws/market-data/', MarketDataConsumer.as_asgi()),
]
```

#### TradingConsumer
```python
class TradingConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Authentification WebSocket
        pass
    
    async def disconnect(self, close_code):
        # Nettoyage de la connexion
        pass
    
    async def receive(self, text_data):
        # Réception des messages
        pass
    
    async def send_trade_update(self, event):
        # Envoi des mises à jour de trading
        pass
```

### Authentification

#### JWT Tokens
```python
# settings.py
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
}
```

#### Permissions
```python
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly

class TradeViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = TradeSerializer
    
    def get_queryset(self):
        return Trade.objects.filter(user=self.request.user)
```

## Développement

### Ajout de nouvelles fonctionnalités

#### 1. Créer un modèle
```python
# trading/models.py
class NewFeature(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'trading_new_feature'
        ordering = ['-created_at']
```

#### 2. Créer un serializer
```python
# trading/serializers.py
class NewFeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewFeature
        fields = '__all__'
        read_only_fields = ['user', 'created_at']
```

#### 3. Créer une vue
```python
# trading/views.py
class NewFeatureViewSet(viewsets.ModelViewSet):
    serializer_class = NewFeatureSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return NewFeature.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
```

#### 4. Ajouter l'URL
```python
# trading/urls.py
router.register(r'new-features', views.NewFeatureViewSet, basename='new-feature')
```

### Tests

#### Tests unitaires
```python
# trading/tests.py
from django.test import TestCase
from django.contrib.auth.models import User
from .models import Trade

class TradeModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_trade_creation(self):
        trade = Trade.objects.create(
            user=self.user,
            pair='BTC/USDT',
            type='buy',
            amount=100.00
        )
        self.assertEqual(trade.pair, 'BTC/USDT')
        self.assertEqual(trade.type, 'buy')
```

#### Tests d'intégration
```python
# trading/tests.py
from rest_framework.test import APITestCase
from rest_framework import status

class TradeAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
    
    def test_create_trade(self):
        data = {
            'pair': 'BTC/USDT',
            'type': 'buy',
            'amount': 100.00
        }
        response = self.client.post('/api/trading/trades/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
```

### Tâches Celery

#### Créer une nouvelle tâche
```python
# trading/tasks.py
@shared_task
def new_feature_task(user_id):
    try:
        user = User.objects.get(id=user_id)
        # Logique de la tâche
        return f"Tâche terminée pour {user.username}"
    except User.DoesNotExist:
        return "Utilisateur non trouvé"
```

#### Planifier une tâche
```python
# celery_beat_schedule.py
CELERY_BEAT_SCHEDULE = {
    'new-feature-task': {
        'task': 'trading.tasks.new_feature_task',
        'schedule': crontab(hour=9, minute=0),  # Tous les jours à 9h00
    },
}
```

## Déploiement

### Production

#### Configuration serveur
```bash
# Installer les dépendances système
sudo apt update
sudo apt install python3-pip python3-venv nginx redis-server postgresql

# Créer l'utilisateur Django
sudo useradd -m -d /home/django django
sudo usermod -aG sudo django
```

#### Configuration PostgreSQL
```bash
sudo -u postgres createuser django
sudo -u postgres createdb trading_ai_platform
sudo -u postgres psql
GRANT ALL PRIVILEGES ON DATABASE trading_ai_platform TO django;
\q
```

#### Configuration Gunicorn
```bash
# /etc/systemd/system/trading-ai.service
[Unit]
Description=Trading AI Platform
After=network.target

[Service]
User=django
Group=www-data
WorkingDirectory=/home/django/trading_ai_platform
Environment="PATH=/home/django/trading_ai_platform/venv/bin"
ExecStart=/home/django/trading_ai_platform/venv/bin/gunicorn --workers 3 --bind unix:/home/django/trading_ai_platform/trading_ai.sock trading_ai_platform.wsgi:application

[Install]
WantedBy=multi-user.target
```

#### Configuration Nginx
```nginx
# /etc/nginx/sites-available/trading-ai
server {
    listen 80;
    server_name your-domain.com;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        root /home/django/trading_ai_platform;
    }

    location /media/ {
        root /home/django/trading_ai_platform;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/home/django/trading_ai_platform/trading_ai.sock;
    }
}
```

#### Variables d'environnement production
```bash
# .env
DEBUG=False
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=your-domain.com,www.your-domain.com

DATABASE_URL=postgresql://django:password@localhost/trading_ai_platform
REDIS_URL=redis://localhost:6379

# Sécurité
CSRF_COOKIE_SECURE=True
SESSION_COOKIE_SECURE=True
SECURE_SSL_REDIRECT=True
```

### Docker (Optionnel)

#### Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "trading_ai_platform.wsgi:application"]
```

#### Docker Compose
```yaml
# docker-compose.yml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/trading_ai
      - REDIS_URL=redis://redis:6379

  db:
    image: postgres:13
    environment:
      - POSTGRES_DB=trading_ai
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:6-alpine

volumes:
  postgres_data:
```

## Tests

### Exécution des tests
```bash
# Tests complets
python manage.py test

# Tests d'une app spécifique
python manage.py test trading

# Tests avec couverture
coverage run --source='.' manage.py test
coverage report
coverage html

# Tests de performance
python manage.py test --settings=trading_ai_platform.settings.test
```

### Configuration des tests
```python
# trading_ai_platform/settings/test.py
from .base import *

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
    }
}

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
```

### Tests automatisés
```bash
# GitHub Actions
.github/workflows/tests.yml

# Pre-commit hooks
pre-commit install

# Tests de linting
flake8 .
black --check .
isort --check-only .
```

---

**Support développeur** : dev@tradingai.com
**Documentation API** : https://api.tradingai.com/docs/
**Repository** : https://github.com/your-org/trading-ai-platform
