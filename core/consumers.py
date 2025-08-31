import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from .models import MarketData, Notification


class TradingConsumer(AsyncWebsocketConsumer):
    """Consommateur WebSocket pour les données de trading en temps réel"""
    
    async def connect(self):
        """Connexion WebSocket"""
        self.user = self.scope["user"]
        
        if isinstance(self.user, AnonymousUser):
            await self.close()
            return
        
        self.user_group_name = f"user_{self.user.id}"
        
        # Rejoindre le groupe utilisateur
        await self.channel_layer.group_add(
            self.user_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Envoyer un message de connexion
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': 'Connexion WebSocket établie'
        }))
    
    async def disconnect(self, close_code):
        """Déconnexion WebSocket"""
        # Quitter le groupe utilisateur
        await self.channel_layer.group_discard(
            self.user_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Réception de messages du client"""
        try:
            text_data_json = json.loads(text_data)
            message_type = text_data_json.get('type')
            
            if message_type == 'subscribe_symbol':
                symbol = text_data_json.get('symbol')
                await self.subscribe_to_symbol(symbol)
            elif message_type == 'ping':
                await self.send(text_data=json.dumps({'type': 'pong'}))
                
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Format JSON invalide'
            }))
    
    async def subscribe_to_symbol(self, symbol):
        """S'abonner à un symbole de trading"""
        # Ajouter l'utilisateur au groupe du symbole
        symbol_group = f"symbol_{symbol}"
        await self.channel_layer.group_add(
            symbol_group,
            self.channel_name
        )
        
        await self.send(text_data=json.dumps({
            'type': 'subscription_confirmed',
            'symbol': symbol,
            'message': f'Abonné à {symbol}'
        }))
    
    async def market_data_update(self, event):
        """Envoyer les mises à jour des données de marché"""
        await self.send(text_data=json.dumps({
            'type': 'market_data_update',
            'symbol': event['symbol'],
            'price': event['price'],
            'volume': event['volume'],
            'timestamp': event['timestamp']
        }))
    
    async def ai_signal(self, event):
        """Envoyer les signaux IA"""
        await self.send(text_data=json.dumps({
            'type': 'ai_signal',
            'symbol': event['symbol'],
            'signal': event['signal'],
            'confidence': event['confidence'],
            'timestamp': event['timestamp']
        }))
    
    async def trade_update(self, event):
        """Envoyer les mises à jour des trades"""
        await self.send(text_data=json.dumps({
            'type': 'trade_update',
            'trade_id': event['trade_id'],
            'status': event['status'],
            'profit': event['profit'],
            'timestamp': event['timestamp']
        }))
    
    async def notification(self, event):
        """Envoyer les notifications"""
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'title': event['title'],
            'message': event['message'],
            'notification_type': event['notification_type'],
            'timestamp': event['timestamp']
        }))


class MarketDataConsumer(AsyncWebsocketConsumer):
    """Consommateur pour les données de marché publiques"""
    
    async def connect(self):
        """Connexion WebSocket"""
        await self.accept()
        
        # Rejoindre le groupe des données de marché publiques
        await self.channel_layer.group_add(
            "market_data_public",
            self.channel_name
        )
    
    async def disconnect(self, close_code):
        """Déconnexion WebSocket"""
        await self.channel_layer.group_discard(
            "market_data_public",
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Réception de messages"""
        try:
            text_data_json = json.loads(text_data)
            message_type = text_data_json.get('type')
            
            if message_type == 'ping':
                await self.send(text_data=json.dumps({'type': 'pong'}))
                
        except json.JSONDecodeError:
            pass
    
    async def market_data_update(self, event):
        """Envoyer les mises à jour des données de marché"""
        await self.send(text_data=json.dumps({
            'type': 'market_data_update',
            'symbol': event['symbol'],
            'price': event['price'],
            'volume': event['volume'],
            'timestamp': event['timestamp']
        }))
