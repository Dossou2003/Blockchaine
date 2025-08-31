# Trading AI Platform

Une plateforme de trading intelligente basée sur l'intelligence artificielle pour analyser les marchés financiers et générer des signaux de trading automatisés.

## 🚀 Fonctionnalités

### 🤖 Intelligence Artificielle
- **Modèles LSTM** pour la prédiction de prix
- **Analyse technique avancée** avec indicateurs multiples
- **Génération automatique de signaux** de trading
- **Validation et évaluation** des prédictions

### 📊 Dashboard Interactif
- **Tableau de bord en temps réel** avec métriques de performance
- **Graphiques de trading** avec Chart.js
- **Statistiques détaillées** (win rate, profit factor, drawdown)
- **Suivi des positions** ouvertes et fermées

### 💼 Gestion des Trades
- **Système de positions** avec gestion des risques
- **Stop-loss et take-profit** automatiques
- **Historique complet** des trades
- **Mode démo et réel** séparés

### 🔔 Notifications
- **Alertes en temps réel** pour les signaux IA
- **Notifications de trading** (ouverture/fermeture de positions)
- **Alertes de risque** (drawdown, pertes quotidiennes)

### 🛡️ Gestion des Risques
- **Limites de position** configurables
- **Contrôle du drawdown** maximum
- **Limites de perte** quotidienne
- **Paramètres de risque** personnalisables

## 🛠️ Technologies Utilisées

### Backend
- **Django 4.2.7** - Framework web Python
- **Django REST Framework** - API REST
- **Celery** - Tâches asynchrones
- **PostgreSQL/SQLite** - Base de données
- **Redis** - Cache et broker de messages

### Frontend
- **HTML5/CSS3** - Interface utilisateur
- **Tailwind CSS** - Framework CSS
- **JavaScript/Chart.js** - Graphiques interactifs
- **WebSockets** - Communication temps réel

### IA & Machine Learning
- **TensorFlow/Keras** - Modèles de deep learning
- **Scikit-learn** - Algorithmes de ML
- **Pandas/NumPy** - Manipulation de données
- **TA-Lib** - Indicateurs techniques

## 📦 Installation

### Prérequis
- Python 3.10+
- Node.js (optionnel pour le frontend)
- Redis (pour Celery)
- PostgreSQL (recommandé pour la production)

### Installation locale

1. **Cloner le repository**
```bash
git clone https://github.com/Dossou2003/Blockchaine.git
cd Blockchaine
```

2. **Créer un environnement virtuel**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Configurer la base de données**
```bash
python manage.py makemigrations
python manage.py migrate
```

5. **Créer un superutilisateur**
```bash
python manage.py createsuperuser
```

6. **Lancer le serveur de développement**
```bash
python manage.py runserver
```

### Configuration des tâches asynchrones

1. **Démarrer Redis**
```bash
redis-server
```

2. **Lancer Celery**
```bash
celery -A trading_ai_platform worker -l info
```

3. **Lancer Celery Beat (pour les tâches périodiques)**
```bash
celery -A trading_ai_platform beat -l info
```

## 🏗️ Architecture du Projet

```
trading_ai_platform/
├── core/                   # Fonctionnalités principales
│   ├── models.py          # Modèles de base (MarketData, TradingPair)
│   ├── views.py           # API REST
│   ├── views_web.py       # Vues web
│   └── consumers.py       # WebSockets
├── trading/               # Module de trading
│   ├── models.py          # Trade, Position, RiskManagement
│   ├── views.py           # API trading
│   └── tasks.py           # Tâches Celery
├── ai_engine/             # Module IA
│   ├── models.py          # AIModel, AISignal, MarketAnalysis
│   ├── ai_models.py       # Classes de modèles ML
│   └── tasks.py           # Tâches IA
├── users/                 # Gestion des utilisateurs
│   ├── models.py          # UserProfile
│   └── views.py           # API utilisateurs
├── templates/             # Templates HTML
├── static/                # Fichiers statiques
└── manage.py              # Script de gestion Django
```

## 🔧 Configuration

### Variables d'environnement

Créer un fichier `.env` à la racine du projet :

```env
# Django
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Base de données
DATABASE_URL=postgresql://user:password@localhost:5432/trading_ai

# Redis
REDIS_URL=redis://localhost:6379/0

# API Keys (optionnel)
BINANCE_API_KEY=your-binance-api-key
BINANCE_SECRET_KEY=your-binance-secret-key

# Email (optionnel)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Configuration des modèles IA

Les modèles IA peuvent être configurés via l'interface d'administration Django :

1. Accéder à `/admin/`
2. Créer un nouveau modèle dans `AI Models`
3. Configurer les paramètres (type, symboles, hyperparamètres)
4. Lancer l'entraînement via les tâches Celery

## 📈 Utilisation

### 1. Créer un compte
- Accéder à `/register/`
- Créer un compte utilisateur
- Activer le mode démo pour commencer

### 2. Configurer le profil
- Aller dans `Mon Profil`
- Configurer les paramètres de risque
- Choisir les symboles préférés

### 3. Consulter les signaux IA
- Accéder à `Signaux IA`
- Analyser les prédictions générées
- Suivre la précision des modèles

### 4. Trader
- Aller dans `Trading`
- Ouvrir des positions basées sur les signaux
- Suivre les performances en temps réel

### 5. Surveiller le dashboard
- Consulter le `Dashboard` principal
- Analyser les métriques de performance
- Suivre l'évolution du portfolio

## 🔒 Sécurité

- **Authentification** : Système de connexion sécurisé
- **Autorisation** : Contrôle d'accès basé sur les rôles
- **Validation** : Vérification des données d'entrée
- **Chiffrement** : Protection des données sensibles
- **Audit** : Logs de toutes les actions importantes

## 🧪 Tests

```bash
# Lancer tous les tests
python manage.py test

# Tests spécifiques
python manage.py test trading.tests
python manage.py test ai_engine.tests
python manage.py test core.tests
```

## 📊 Métriques de Performance

La plateforme calcule automatiquement :

- **Win Rate** : Pourcentage de trades gagnants
- **Profit Factor** : Ratio profit/perte
- **Sharpe Ratio** : Rendement ajusté au risque
- **Maximum Drawdown** : Perte maximale en baisse
- **Total Return** : Rendement total du portfolio

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## ⚠️ Avertissement

**ATTENTION** : Ce logiciel est fourni à des fins éducatives et de recherche. Le trading comporte des risques de perte. Ne tradez jamais avec de l'argent que vous ne pouvez pas vous permettre de perdre.

## 📞 Support

- **Issues** : [GitHub Issues](https://github.com/Dossou2003/Blockchaine/issues)
- **Email** : [Votre email]
- **Documentation** : [Wiki du projet](https://github.com/Dossou2003/Blockchaine/wiki)

## 🚀 Roadmap

- [ ] Intégration avec plus d'exchanges
- [ ] Modèles de deep learning avancés
- [ ] Interface mobile responsive
- [ ] Backtesting automatisé
- [ ] Alertes par email/SMS
- [ ] API publique pour développeurs
- [ ] Intégration DeFi
- [ ] Support multi-devises

---

**Développé avec ❤️ pour la communauté trading**
