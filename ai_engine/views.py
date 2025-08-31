from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.conf import settings
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import logging

from .models import AIModel, AISignal, MarketAnalysis, PredictionAccuracy
from .serializers import (
    AIModelSerializer, AISignalSerializer, MarketAnalysisSerializer,
    PredictionAccuracySerializer, SignalGenerationSerializer,
    SignalValidationSerializer, ModelTrainingSerializer, MarketPredictionSerializer
)
from .ai_models import TradingSignalGenerator, LSTMModel, TechnicalIndicators, ModelEvaluator
from core.models import MarketData, Notification
from trading.models import Trade

logger = logging.getLogger(__name__)


class AIModelViewSet(viewsets.ModelViewSet):
    """Vue pour la gestion des modèles IA"""
    queryset = AIModel.objects.all()
    serializer_class = AIModelSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """Activer un modèle IA"""
        model = self.get_object()
        
        # Désactiver tous les autres modèles
        AIModel.objects.update(is_active=False)
        
        # Activer le modèle sélectionné
        model.is_active = True
        model.save()
        
        return Response({
            "message": f"Modèle {model.name} activé avec succès",
            "model": AIModelSerializer(model).data
        })
    
    @action(detail=True, methods=['post'])
    def evaluate(self, request, pk=None):
        """Évaluer la performance d'un modèle IA"""
        model = self.get_object()
        
        try:
            # Charger le modèle
            ai_model = LSTMModel()
            ai_model.load_model(model.file_path)
            
            # Récupérer les données de test (derniers 30 jours)
            end_date = timezone.now()
            start_date = end_date - timedelta(days=30)
            
            market_data = MarketData.objects.filter(
                symbol='BTCUSDT',  # Pour l'exemple
                timestamp__range=(start_date, end_date)
            ).order_by('timestamp')
            
            if not market_data.exists():
                return Response(
                    {"error": "Pas assez de données pour l'évaluation"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Convertir en DataFrame
            data_list = []
            for md in market_data:
                data_list.append({
                    'timestamp': md.timestamp,
                    'open': float(md.price),
                    'high': float(md.price),
                    'low': float(md.price),
                    'close': float(md.price),
                    'volume': float(md.volume)
                })
            
            df = pd.DataFrame(data_list)
            
            # Évaluer le modèle
            evaluation_results = ModelEvaluator.evaluate_model(ai_model, df)
            
            if 'error' in evaluation_results:
                return Response(
                    {"error": evaluation_results['error']},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Mettre à jour la précision du modèle
            model.accuracy = evaluation_results['accuracy'] * 100
            model.save()
            
            return Response(evaluation_results)
            
        except Exception as e:
            logger.error(f"Erreur lors de l'évaluation du modèle: {e}")
            return Response(
                {"error": f"Erreur lors de l'évaluation: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AISignalViewSet(viewsets.ModelViewSet):
    """Vue pour la gestion des signaux IA"""
    queryset = AISignal.objects.all()
    serializer_class = AISignalSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = AISignal.objects.all()
        symbol = self.request.query_params.get('symbol', None)
        if symbol:
            queryset = queryset.filter(symbol=symbol)
        
        # Filtrer par niveau de confiance
        min_confidence = self.request.query_params.get('min_confidence', None)
        if min_confidence:
            queryset = queryset.filter(confidence__gte=float(min_confidence))
        
        return queryset.order_by('-created_at')
    
    @action(detail=False, methods=['post'])
    def generate(self, request):
        """Générer un nouveau signal IA"""
        serializer = SignalGenerationSerializer(data=request.data)
        if serializer.is_valid():
            try:
                symbol = serializer.validated_data['symbol']
                confidence_threshold = serializer.validated_data.get('confidence_threshold', 0.7)
                
                # Récupérer le modèle IA actif
                active_model = AIModel.objects.filter(is_active=True).first()
                if not active_model:
                    return Response(
                        {"error": "Aucun modèle IA actif"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Récupérer les données de marché récentes
                end_date = timezone.now()
                start_date = end_date - timedelta(days=7)
                
                market_data = MarketData.objects.filter(
                    symbol=symbol,
                    timestamp__range=(start_date, end_date)
                ).order_by('timestamp')
                
                if not market_data.exists():
                    return Response(
                        {"error": f"Pas de données disponibles pour {symbol}"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Convertir en DataFrame
                data_list = []
                for md in market_data:
                    data_list.append({
                        'timestamp': md.timestamp,
                        'open': float(md.price),
                        'high': float(md.price),
                        'low': float(md.price),
                        'close': float(md.price),
                        'volume': float(md.volume)
                    })
                
                df = pd.DataFrame(data_list)
                
                # Générer le signal
                signal_generator = TradingSignalGenerator(active_model.file_path)
                signal_data = signal_generator.generate_signal(df, confidence_threshold)
                
                if 'error' in signal_data:
                    return Response(
                        {"error": signal_data['error']},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Créer le signal en base
                ai_signal = AISignal.objects.create(
                    symbol=symbol,
                    signal_type=signal_data['signal_type'],
                    confidence=signal_data['confidence'],
                    price_at_signal=signal_data['price_at_signal'],
                    ai_model=active_model,
                    technical_indicators=signal_data['technical_indicators'],
                    market_conditions=signal_data['market_conditions'],
                    prediction_horizon=serializer.validated_data.get('prediction_horizon', 24)
                )
                
                # Envoyer le signal via WebSocket
                self.send_signal_websocket(ai_signal)
                
                # Créer une notification
                Notification.objects.create(
                    user=request.user,
                    title=f"Signal IA {symbol}",
                    message=f"Nouveau signal {signal_data['signal_type'].upper()} pour {symbol} (Confiance: {signal_data['confidence']:.1%})",
                    notification_type="trade"
                )
                
                return Response({
                    "message": "Signal généré avec succès",
                    "signal": AISignalSerializer(ai_signal).data
                })
                
            except Exception as e:
                logger.error(f"Erreur lors de la génération du signal: {e}")
                return Response(
                    {"error": f"Erreur lors de la génération: {str(e)}"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def validate(self, request, pk=None):
        """Valider un signal IA après son expiration"""
        signal = self.get_object()
        serializer = SignalValidationSerializer(data=request.data)
        
        if serializer.is_valid():
            try:
                actual_price_change = serializer.validated_data['actual_price_change']
                validation_result = serializer.validated_data['validation_result']
                
                # Récupérer le prix actuel
                latest_market_data = MarketData.objects.filter(symbol=signal.symbol).order_by('-timestamp').first()
                if latest_market_data:
                    current_price = latest_market_data.price
                    price_change_percentage = ((current_price - signal.price_at_signal) / signal.price_at_signal) * 100
                    
                    signal.actual_price_change = price_change_percentage
                    signal.validation_result = validation_result
                    signal.is_validated = True
                    signal.save()
                    
                    return Response({
                        "message": "Signal validé avec succès",
                        "signal": AISignalSerializer(signal).data
                    })
                else:
                    return Response(
                        {"error": "Données de marché non disponibles"},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                    
            except Exception as e:
                logger.error(f"Erreur lors de la validation: {e}")
                return Response(
                    {"error": f"Erreur lors de la validation: {str(e)}"},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def send_signal_websocket(self, signal):
        """Envoyer le signal via WebSocket"""
        try:
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                f"symbol_{signal.symbol}",
                {
                    'type': 'ai_signal',
                    'symbol': signal.symbol,
                    'signal': signal.signal_type,
                    'confidence': float(signal.confidence),
                    'timestamp': signal.created_at.isoformat()
                }
            )
        except Exception as e:
            logger.error(f"Erreur WebSocket: {e}")


class MarketAnalysisViewSet(viewsets.ReadOnlyModelViewSet):
    """Vue pour l'analyse de marché"""
    queryset = MarketAnalysis.objects.all()
    serializer_class = MarketAnalysisSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = MarketAnalysis.objects.all()
        symbol = self.request.query_params.get('symbol', None)
        if symbol:
            queryset = queryset.filter(symbol=symbol)
        
        # Limiter aux 1000 dernières analyses
        limit = int(self.request.query_params.get('limit', 1000))
        return queryset[:limit]
    
    @action(detail=False, methods=['post'])
    def analyze(self, request):
        """Analyser le marché en temps réel"""
        symbol = request.data.get('symbol', 'BTCUSDT')
        
        try:
            # Récupérer les données récentes
            end_date = timezone.now()
            start_date = end_date - timedelta(days=30)
            
            market_data = MarketData.objects.filter(
                symbol=symbol,
                timestamp__range=(start_date, end_date)
            ).order_by('timestamp')
            
            if not market_data.exists():
                return Response(
                    {"error": f"Pas de données disponibles pour {symbol}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Convertir en DataFrame
            data_list = []
            for md in market_data:
                data_list.append({
                    'timestamp': md.timestamp,
                    'open': float(md.price),
                    'high': float(md.price),
                    'low': float(md.price),
                    'close': float(md.price),
                    'volume': float(md.volume)
                })
            
            df = pd.DataFrame(data_list)
            
            # Calculer les indicateurs techniques
            df_with_indicators = TechnicalIndicators.calculate_all_indicators(df)
            
            # Analyser les patterns
            patterns = self._detect_patterns(df_with_indicators)
            trend = self._determine_trend(df_with_indicators)
            sentiment = self._analyze_sentiment(df_with_indicators)
            
            # Créer l'analyse de marché
            analysis = MarketAnalysis.objects.create(
                symbol=symbol,
                open_price=df_with_indicators['open'].iloc[-1],
                high_price=df_with_indicators['high'].iloc[-1],
                low_price=df_with_indicators['low'].iloc[-1],
                close_price=df_with_indicators['close'].iloc[-1],
                volume=df_with_indicators['volume'].iloc[-1],
                rsi=df_with_indicators['rsi'].iloc[-1] if 'rsi' in df_with_indicators.columns else None,
                macd=df_with_indicators['macd'].iloc[-1] if 'macd' in df_with_indicators.columns else None,
                macd_signal=df_with_indicators['macd_signal'].iloc[-1] if 'macd_signal' in df_with_indicators.columns else None,
                macd_histogram=df_with_indicators['macd_histogram'].iloc[-1] if 'macd_histogram' in df_with_indicators.columns else None,
                bollinger_upper=df_with_indicators['bb_upper'].iloc[-1] if 'bb_upper' in df_with_indicators.columns else None,
                bollinger_middle=df_with_indicators['bb_middle'].iloc[-1] if 'bb_middle' in df_with_indicators.columns else None,
                bollinger_lower=df_with_indicators['bb_lower'].iloc[-1] if 'bb_lower' in df_with_indicators.columns else None,
                ema_20=df_with_indicators['ema_20'].iloc[-1] if 'ema_20' in df_with_indicators.columns else None,
                ema_50=df_with_indicators['ema_50'].iloc[-1] if 'ema_50' in df_with_indicators.columns else None,
                sma_200=df_with_indicators['sma_200'].iloc[-1] if 'sma_200' in df_with_indicators.columns else None,
                detected_patterns=patterns,
                trend_direction=trend,
                ai_sentiment=sentiment['sentiment'],
                sentiment_score=sentiment['score']
            )
            
            return Response({
                "message": "Analyse de marché créée",
                "analysis": MarketAnalysisSerializer(analysis).data
            })
            
        except Exception as e:
            logger.error(f"Erreur lors de l'analyse: {e}")
            return Response(
                {"error": f"Erreur lors de l'analyse: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _detect_patterns(self, df):
        """Détecter les patterns de prix"""
        patterns = []
        
        # Pattern de double top/bottom
        if len(df) >= 20:
            recent_highs = df['high'].rolling(window=5).max()
            recent_lows = df['low'].rolling(window=5).min()
            
            if recent_highs.iloc[-1] == recent_highs.iloc[-5]:
                patterns.append('double_top')
            elif recent_lows.iloc[-1] == recent_lows.iloc[-5]:
                patterns.append('double_bottom')
        
        # Pattern de support/résistance
        if len(df) >= 50:
            support_level = df['low'].rolling(window=20).min().iloc[-1]
            resistance_level = df['high'].rolling(window=20).max().iloc[-1]
            
            current_price = df['close'].iloc[-1]
            if abs(current_price - support_level) / support_level < 0.02:
                patterns.append('support_test')
            elif abs(current_price - resistance_level) / resistance_level < 0.02:
                patterns.append('resistance_test')
        
        return patterns
    
    def _determine_trend(self, df):
        """Déterminer la direction de la tendance"""
        if 'ema_20' in df.columns and 'ema_50' in df.columns:
            ema_20_slope = df['ema_20'].diff().iloc[-5:].mean()
            ema_50_slope = df['ema_50'].diff().iloc[-5:].mean()
            
            if ema_20_slope > 0 and ema_50_slope > 0:
                return 'bullish'
            elif ema_20_slope < 0 and ema_50_slope < 0:
                return 'bearish'
            else:
                return 'sideways'
        return 'unknown'
    
    def _analyze_sentiment(self, df):
        """Analyser le sentiment du marché"""
        if 'rsi' in df.columns:
            rsi = df['rsi'].iloc[-1]
            if rsi > 70:
                return {'sentiment': 'negative', 'score': -0.8}
            elif rsi < 30:
                return {'sentiment': 'positive', 'score': 0.8}
            else:
                return {'sentiment': 'neutral', 'score': 0.0}
        return {'sentiment': 'neutral', 'score': 0.0}


class PredictionAccuracyViewSet(viewsets.ReadOnlyModelViewSet):
    """Vue pour la précision des prédictions"""
    queryset = PredictionAccuracy.objects.all()
    serializer_class = PredictionAccuracySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        queryset = PredictionAccuracy.objects.all()
        model_id = self.request.query_params.get('model', None)
        if model_id:
            queryset = queryset.filter(ai_model_id=model_id)
        
        return queryset.order_by('-created_at')
