# Référence API - Trading AI Platform

## Table des matières
1. [Authentification](#authentification)
2. [Endpoints Core](#endpoints-core)
3. [Endpoints Trading](#endpoints-trading)
4. [Endpoints AI Engine](#endpoints-ai-engine)
5. [Endpoints Users](#endpoints-users)
6. [WebSockets](#websockets)
7. [Codes d'erreur](#codes-derreur)
8. [Exemples](#exemples)

## Authentification

### JWT Tokens

La plateforme utilise JWT (JSON Web Tokens) pour l'authentification API.

#### Obtenir un token
```http
POST /api/users/auth/login/
Content-Type: application/json

{
    "username": "votre_username",
    "password": "votre_password"
}
```

**Réponse :**
```json
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
        "id": 1,
        "username": "votre_username",
        "email": "votre@email.com"
    }
}
```

#### Utiliser le token
```http
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

#### Rafraîchir le token
```http
POST /api/users/auth/refresh/
Content-Type: application/json

{
    "refresh": "votre_refresh_token"
}
```

### Session Authentication

Pour l'interface web, l'authentification par session est également supportée.

## Endpoints Core

### Users

#### Liste des utilisateurs
```http
GET /api/users/
Authorization: Bearer {token}
```

**Paramètres de requête :**
- `page` : Numéro de page (défaut: 1)
- `page_size` : Taille de page (défaut: 20)
- `search` : Recherche par username ou email
- `is_active` : Filtrer par statut actif

**Réponse :**
```json
{
    "count": 150,
    "next": "http://api.tradingai.com/api/users/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "username": "trader1",
            "email": "trader1@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "is_active": true,
            "date_joined": "2024-01-15T10:30:00Z",
            "profile": {
                "is_demo_mode": true,
                "current_balance": 10000.00,
                "total_pnl": 250.50
            }
        }
    ]
}
```

#### Détails d'un utilisateur
```http
GET /api/users/{id}/
Authorization: Bearer {token}
```

#### Créer un utilisateur
```http
POST /api/users/
Content-Type: application/json
Authorization: Bearer {token}

{
    "username": "nouveau_trader",
    "email": "nouveau@example.com",
    "password": "motdepasse123",
    "first_name": "Jane",
    "last_name": "Smith"
}
```

#### Modifier un utilisateur
```http
PUT /api/users/{id}/
Content-Type: application/json
Authorization: Bearer {token}

{
    "first_name": "Jane",
    "last_name": "Smith",
    "email": "jane@example.com"
}
```

#### Supprimer un utilisateur
```http
DELETE /api/users/{id}/
Authorization: Bearer {token}
```

### Market Data

#### Liste des données de marché
```http
GET /api/market-data/
Authorization: Bearer {token}
```

**Paramètres de requête :**
- `pair` : Filtre par paire de trading
- `timeframe` : Filtre par intervalle de temps
- `start_date` : Date de début (ISO 8601)
- `end_date` : Date de fin (ISO 8601)
- `limit` : Limite du nombre de résultats

**Réponse :**
```json
{
    "count": 1000,
    "results": [
        {
            "id": 1,
            "pair": "BTC/USDT",
            "timeframe": "1h",
            "timestamp": "2024-01-15T10:00:00Z",
            "open": 45000.00,
            "high": 45200.00,
            "low": 44800.00,
            "close": 45100.00,
            "volume": 1250.50,
            "created_at": "2024-01-15T10:01:00Z"
        }
    ]
}
```

#### Créer des données de marché
```http
POST /api/market-data/
Content-Type: application/json
Authorization: Bearer {token}

{
    "pair": "BTC/USDT",
    "timeframe": "1h",
    "timestamp": "2024-01-15T11:00:00Z",
    "open": 45100.00,
    "high": 45300.00,
    "low": 45000.00,
    "close": 45200.00,
    "volume": 1300.25
}
```

### Trading Pairs

#### Liste des paires de trading
```http
GET /api/trading-pairs/
Authorization: Bearer {token}
```

**Paramètres de requête :**
- `is_active` : Filtrer par statut actif
- `category` : Filtre par catégorie (crypto, forex, stocks)
- `search` : Recherche par nom ou symbole

**Réponse :**
```json
{
    "count": 50,
    "results": [
        {
            "id": 1,
            "name": "Bitcoin/Tether",
            "symbol": "BTC/USDT",
            "base_currency": "BTC",
            "quote_currency": "USDT",
            "category": "crypto",
            "is_active": true,
            "min_trade_amount": 10.00,
            "max_trade_amount": 100000.00,
            "tick_size": 0.01,
            "created_at": "2024-01-01T00:00:00Z"
        }
    ]
}
```

### Notifications

#### Liste des notifications
```http
GET /api/notifications/
Authorization: Bearer {token}
```

**Paramètres de requête :**
- `is_read` : Filtrer par statut de lecture
- `notification_type` : Filtre par type (info, warning, error, success)
- `start_date` : Date de début
- `end_date` : Date de fin

**Réponse :**
```json
{
    "count": 25,
    "results": [
        {
            "id": 1,
            "title": "Nouveau signal IA",
            "message": "Signal d'achat détecté pour BTC/USDT",
            "notification_type": "info",
            "is_read": false,
            "created_at": "2024-01-15T10:30:00Z"
        }
    ]
}
```

#### Marquer comme lu
```http
PATCH /api/notifications/{id}/
Content-Type: application/json
Authorization: Bearer {token}

{
    "is_read": true
}
```

### Dashboard

#### Données du dashboard
```http
GET /api/dashboard/
Authorization: Bearer {token}
```

**Réponse :**
```json
{
    "user_stats": {
        "total_trades": 150,
        "winning_trades": 95,
        "losing_trades": 55,
        "win_rate": 63.33,
        "total_pnl": 1250.75,
        "current_balance": 11250.75
    },
    "market_overview": {
        "active_pairs": 25,
        "total_volume_24h": 1500000.00,
        "market_trend": "bullish"
    },
    "recent_signals": [
        {
            "id": 1,
            "pair": "BTC/USDT",
            "signal_type": "buy",
            "confidence": 85,
            "created_at": "2024-01-15T10:25:00Z"
        }
    ],
    "open_positions": [
        {
            "id": 1,
            "pair": "ETH/USDT",
            "type": "long",
            "size": 2.5,
            "entry_price": 2800.00,
            "current_price": 2850.00,
            "unrealized_pnl": 125.00
        }
    ]
}
```

## Endpoints Trading

### Trades

#### Liste des trades
```http
GET /api/trading/trades/
Authorization: Bearer {token}
```

**Paramètres de requête :**
- `type` : Filtre par type (buy, sell)
- `pair` : Filtre par paire de trading
- `status` : Filtre par statut (open, closed, cancelled)
- `start_date` : Date de début
- `end_date` : Date de fin

**Réponse :**
```json
{
    "count": 150,
    "results": [
        {
            "id": 1,
            "user": 1,
            "pair": "BTC/USDT",
            "type": "buy",
            "size": 0.05,
            "price": 45000.00,
            "amount": 2250.00,
            "status": "closed",
            "stop_loss": 44000.00,
            "take_profit": 47000.00,
            "fees": 2.25,
            "realized_pnl": 150.00,
            "created_at": "2024-01-15T09:00:00Z",
            "closed_at": "2024-01-15T14:00:00Z"
        }
    ]
}
```

#### Créer un trade
```http
POST /api/trading/trades/
Content-Type: application/json
Authorization: Bearer {token}

{
    "pair": "BTC/USDT",
    "type": "buy",
    "size": 0.05,
    "price": 45000.00,
    "stop_loss": 44000.00,
    "take_profit": 47000.00
}
```

#### Modifier un trade
```http
PUT /api/trading/trades/{id}/
Content-Type: application/json
Authorization: Bearer {token}

{
    "stop_loss": 43500.00,
    "take_profit": 47500.00
}
```

#### Fermer un trade
```http
DELETE /api/trading/trades/{id}/
Authorization: Bearer {token}
```

### Positions

#### Positions ouvertes
```http
GET /api/trading/positions/
Authorization: Bearer {token}
```

**Réponse :**
```json
{
    "count": 5,
    "results": [
        {
            "id": 1,
            "user": 1,
            "pair": "BTC/USDT",
            "type": "long",
            "size": 0.05,
            "entry_price": 45000.00,
            "current_price": 45500.00,
            "unrealized_pnl": 25.00,
            "unrealized_pnl_percent": 1.11,
            "stop_loss": 44000.00,
            "take_profit": 47000.00,
            "created_at": "2024-01-15T09:00:00Z"
        }
    ]
}
```

#### Créer une position
```http
POST /api/trading/positions/
Content-Type: application/json
Authorization: Bearer {token}

{
    "pair": "ETH/USDT",
    "type": "long",
    "size": 2.0,
    "entry_price": 2800.00,
    "stop_loss": 2700.00,
    "take_profit": 3000.00
}
```

#### Modifier une position
```http
PUT /api/trading/positions/{id}/
Content-Type: application/json
Authorization: Bearer {token}

{
    "stop_loss": 2750.00,
    "take_profit": 3050.00
}
```

### Trading Sessions

#### Sessions de trading
```http
GET /api/trading/sessions/
Authorization: Bearer {token}
```

**Réponse :**
```json
{
    "count": 10,
    "results": [
        {
            "id": 1,
            "user": 1,
            "start_time": "2024-01-15T09:00:00Z",
            "end_time": "2024-01-15T17:00:00Z",
            "trades_count": 15,
            "total_pnl": 125.50,
            "max_drawdown": -50.00,
            "win_rate": 66.67
        }
    ]
}
```

## Endpoints AI Engine

### AI Models

#### Liste des modèles IA
```http
GET /api/ai/models/
Authorization: Bearer {token}
```

**Paramètres de requête :**
- `is_active` : Filtrer par statut actif
- `model_type` : Filtre par type (lstm, transformer, ensemble)
- `performance_min` : Performance minimale

**Réponse :**
```json
{
    "count": 5,
    "results": [
        {
            "id": 1,
            "name": "LSTM-BTC-1H",
            "model_type": "lstm",
            "version": "1.2.0",
            "is_active": true,
            "accuracy": 78.5,
            "precision": 82.3,
            "recall": 75.8,
            "f1_score": 78.9,
            "last_trained": "2024-01-14T00:00:00Z",
            "created_at": "2024-01-01T00:00:00Z"
        }
    ]
}
```

#### Activer/Désactiver un modèle
```http
PATCH /api/ai/models/{id}/
Content-Type: application/json
Authorization: Bearer {token}

{
    "is_active": false
}
```

### AI Signals

#### Liste des signaux IA
```http
GET /api/ai/signals/
Authorization: Bearer {token}
```

**Paramètres de requête :**
- `pair` : Filtre par paire de trading
- `signal_type` : Filtre par type (buy, sell, hold)
- `confidence_min` : Confiance minimale
- `is_valid` : Filtrer par validité
- `start_date` : Date de début
- `end_date` : Date de fin

**Réponse :**
```json
{
    "count": 100,
    "results": [
        {
            "id": 1,
            "model": 1,
            "pair": "BTC/USDT",
            "signal_type": "buy",
            "confidence": 85,
            "price": 45000.00,
            "is_valid": true,
            "expires_at": "2024-01-15T11:00:00Z",
            "created_at": "2024-01-15T10:00:00Z",
            "validation_result": {
                "is_correct": true,
                "actual_price": 45500.00,
                "pnl": 25.00
            }
        }
    ]
}
```

#### Créer un signal
```http
POST /api/ai/signals/
Content-Type: application/json
Authorization: Bearer {token}

{
    "model": 1,
    "pair": "BTC/USDT",
    "signal_type": "buy",
    "confidence": 85,
    "price": 45000.00,
    "expires_at": "2024-01-15T11:00:00Z"
}
```

### Market Analysis

#### Analyses de marché
```http
GET /api/ai/analysis/
Authorization: Bearer {token}
```

**Paramètres de requête :**
- `pair` : Filtre par paire de trading
- `analysis_type` : Filtre par type (technical, sentiment, fundamental)
- `start_date` : Date de début
- `end_date` : Date de fin

**Réponse :**
```json
{
    "count": 50,
    "results": [
        {
            "id": 1,
            "pair": "BTC/USDT",
            "analysis_type": "technical",
            "timestamp": "2024-01-15T10:00:00Z",
            "indicators": {
                "rsi": 65.4,
                "macd": 0.0023,
                "bollinger": "upper",
                "support": 44000,
                "resistance": 46000
            },
            "score": 78,
            "summary": "Tendance haussière avec support solide",
            "created_at": "2024-01-15T10:01:00Z"
        }
    ]
}
```

## Endpoints Users

### Authentification

#### Connexion
```http
POST /api/users/auth/login/
Content-Type: application/json

{
    "username": "votre_username",
    "password": "votre_password"
}
```

#### Inscription
```http
POST /api/users/auth/register/
Content-Type: application/json

{
    "username": "nouveau_username",
    "email": "nouveau@email.com",
    "password": "motdepasse123",
    "first_name": "Prénom",
    "last_name": "Nom"
}
```

#### Déconnexion
```http
POST /api/users/auth/logout/
Authorization: Bearer {token}
```

### Profil utilisateur

#### Obtenir le profil
```http
GET /api/users/profile/
Authorization: Bearer {token}
```

**Réponse :**
```json
{
    "id": 1,
    "user": {
        "id": 1,
        "username": "trader1",
        "email": "trader@example.com",
        "first_name": "John",
        "last_name": "Doe"
    },
    "is_demo_mode": true,
    "current_balance": 10000.00,
    "demo_balance": 10000.00,
    "real_balance": 0.00,
    "risk_settings": {
        "max_position_size": 1000.00,
        "max_daily_loss": 500.00,
        "max_drawdown": 20.0
    },
    "notification_preferences": {
        "email_notifications": true,
        "push_notifications": true,
        "trading_alerts": true
    },
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-15T10:30:00Z"
}
```

#### Modifier le profil
```http
PUT /api/users/profile/
Content-Type: application/json
Authorization: Bearer {token}

{
    "first_name": "John",
    "last_name": "Smith",
    "risk_settings": {
        "max_position_size": 1500.00,
        "max_daily_loss": 750.00,
        "max_drawdown": 25.0
    }
}
```

#### Changer le mot de passe
```http
POST /api/users/profile/change-password/
Content-Type: application/json
Authorization: Bearer {token}

{
    "current_password": "ancien_motdepasse",
    "new_password": "nouveau_motdepasse"
}
```

## WebSockets

### Connexion

#### Trading WebSocket
```javascript
const socket = new WebSocket('ws://localhost:8000/ws/trading/');

socket.onopen = function(e) {
    console.log('Connexion WebSocket établie');
    
    // Authentification
    socket.send(JSON.stringify({
        'type': 'authentication',
        'token': 'votre_jwt_token'
    }));
};

socket.onmessage = function(event) {
    const data = JSON.parse(event.data);
    
    switch(data.type) {
        case 'trade_update':
            console.log('Mise à jour trade:', data.trade);
            break;
        case 'position_update':
            console.log('Mise à jour position:', data.position);
            break;
        case 'market_update':
            console.log('Mise à jour marché:', data.market_data);
            break;
    }
};
```

#### Market Data WebSocket
```javascript
const marketSocket = new WebSocket('ws://localhost:8000/ws/market-data/');

marketSocket.onopen = function(e) {
    console.log('Connexion Market Data établie');
    
    // S'abonner à une paire
    marketSocket.send(JSON.stringify({
        'type': 'subscribe',
        'pair': 'BTC/USDT',
        'timeframe': '1m'
    }));
};
```

### Types de messages

#### Trade Update
```json
{
    "type": "trade_update",
    "trade": {
        "id": 1,
        "pair": "BTC/USDT",
        "type": "buy",
        "status": "executed",
        "price": 45000.00,
        "size": 0.05,
        "timestamp": "2024-01-15T10:30:00Z"
    }
}
```

#### Position Update
```json
{
    "type": "position_update",
    "position": {
        "id": 1,
        "pair": "BTC/USDT",
        "unrealized_pnl": 25.00,
        "current_price": 45500.00,
        "timestamp": "2024-01-15T10:30:00Z"
    }
}
```

#### Market Update
```json
{
    "type": "market_update",
    "pair": "BTC/USDT",
    "price": 45500.00,
    "change_24h": 2.5,
    "volume_24h": 1500000.00,
    "timestamp": "2024-01-15T10:30:00Z"
}
```

## Codes d'erreur

### Codes HTTP

- `200 OK` : Requête réussie
- `201 Created` : Ressource créée avec succès
- `400 Bad Request` : Requête malformée
- `401 Unauthorized` : Authentification requise
- `403 Forbidden` : Accès refusé
- `404 Not Found` : Ressource non trouvée
- `429 Too Many Requests` : Limite de taux dépassée
- `500 Internal Server Error` : Erreur serveur

### Codes d'erreur personnalisés

```json
{
    "error": {
        "code": "INSUFFICIENT_BALANCE",
        "message": "Solde insuffisant pour exécuter ce trade",
        "details": {
            "required": 1000.00,
            "available": 500.00
        }
    }
}
```

**Codes d'erreur courants :**
- `INSUFFICIENT_BALANCE` : Solde insuffisant
- `INVALID_TRADE_PARAMS` : Paramètres de trade invalides
- `POSITION_NOT_FOUND` : Position non trouvée
- `SIGNAL_EXPIRED` : Signal IA expiré
- `MODEL_NOT_ACTIVE` : Modèle IA non actif
- `RATE_LIMIT_EXCEEDED` : Limite de taux dépassée

## Exemples

### Créer et exécuter un trade

```javascript
// 1. Connexion
const loginResponse = await fetch('/api/users/auth/login/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        username: 'trader1',
        password: 'password123'
    })
});

const { access } = await loginResponse.json();

// 2. Créer un trade
const tradeResponse = await fetch('/api/trading/trades/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${access}`
    },
    body: JSON.stringify({
        pair: 'BTC/USDT',
        type: 'buy',
        size: 0.05,
        price: 45000.00,
        stop_loss: 44000.00,
        take_profit: 47000.00
    })
});

const trade = await tradeResponse.json();
console.log('Trade créé:', trade);

// 3. Écouter les mises à jour
const socket = new WebSocket('ws://localhost:8000/ws/trading/');
socket.onmessage = function(event) {
    const data = JSON.parse(event.data);
    if (data.type === 'trade_update' && data.trade.id === trade.id) {
        console.log('Trade mis à jour:', data.trade);
    }
};
```

### Analyser les signaux IA

```javascript
// Obtenir les signaux récents
const signalsResponse = await fetch('/api/ai/signals/?confidence_min=80&is_valid=true', {
    headers: {
        'Authorization': `Bearer ${access}`
    }
});

const signals = await signalsResponse.json();

// Filtrer les signaux d'achat
const buySignals = signals.results.filter(signal => 
    signal.signal_type === 'buy' && 
    signal.confidence >= 85
);

console.log('Signaux d\'achat forts:', buySignals);

// Créer des trades basés sur les signaux
for (const signal of buySignals) {
    const tradeResponse = await fetch('/api/trading/trades/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${access}`
        },
        body: JSON.stringify({
            pair: signal.pair,
            type: 'buy',
            size: 0.01, // Taille minimale
            price: signal.price,
            stop_loss: signal.price * 0.95, // 5% de SL
            take_profit: signal.price * 1.10 // 10% de TP
        })
    });
    
    if (tradeResponse.ok) {
        console.log(`Trade créé pour ${signal.pair}`);
    }
}
```

### Gestion des positions

```javascript
// Obtenir les positions ouvertes
const positionsResponse = await fetch('/api/trading/positions/', {
    headers: {
        'Authorization': `Bearer ${access}`
    }
});

const positions = await positionsResponse.json();

// Surveiller les positions en temps réel
const socket = new WebSocket('ws://localhost:8000/ws/trading/');
socket.onmessage = function(event) {
    const data = JSON.parse(event.data);
    
    if (data.type === 'position_update') {
        const position = data.position;
        
        // Vérifier le stop loss
        if (position.unrealized_pnl < -100) {
            console.log(`Position ${position.id} en perte importante`);
        }
        
        // Vérifier le take profit
        if (position.unrealized_pnl > 200) {
            console.log(`Position ${position.id} en gain important`);
        }
    }
};

// Fermer une position
async function closePosition(positionId) {
    const response = await fetch(`/api/trading/positions/${positionId}/`, {
        method: 'DELETE',
        headers: {
            'Authorization': `Bearer ${access}`
        }
    });
    
    if (response.ok) {
        console.log(`Position ${positionId} fermée`);
    }
}
```

---

**Base URL** : `https://api.tradingai.com`
**Version API** : v1
**Support** : api-support@tradingai.com
**Documentation interactive** : https://api.tradingai.com/docs/
