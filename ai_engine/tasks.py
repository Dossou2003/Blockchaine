from celery import shared_task
from django.utils import timezone
from datetime import timedelta
import logging
import os
import json

from .models import AIModel, AISignal, MarketAnalysis, PredictionAccuracy
from core.models import MarketData, TradingPair, Notification
from .ai_models import LSTMModel, TradingSignalGenerator, ModelEvaluator

logger = logging.getLogger(__name__)


@shared_task
def train_ai_model(model_id):
    """Entraîner un modèle d'IA"""
    try:
        model = AIModel.objects.get(id=model_id)
        
        # Marquer le modèle comme en cours d'entraînement
        model.is_active = False
        model.save()
        
        # Récupérer les données d'entraînement
        training_data = get_training_data(model.symbol, model.parameters.get('training_period', 90))
        
        if not training_data:
            raise ValueError(f"Aucune donnée d'entraînement disponible pour {model.symbol}")
        
        # Créer et entraîner le modèle
        if model.model_type == 'lstm':
            ai_model = LSTMModel(
                sequence_length=model.parameters.get('sequence_length', 60),
                units=model.parameters.get('units', 50),
                dropout=model.parameters.get('dropout', 0.2)
            )
        else:
            raise ValueError(f"Type de modèle non supporté: {model.model_type}")
        
        # Entraîner le modèle
        history = ai_model.train(
            training_data,
            epochs=model.parameters.get('epochs', 100),
            batch_size=model.parameters.get('batch_size', 32),
            validation_split=0.2
        )
        
        # Évaluer le modèle
        evaluator = ModelEvaluator()
        accuracy = evaluator.evaluate_model(ai_model, training_data)
        
        # Sauvegarder le modèle
        model_path = f"models/{model.name}_{model.id}.h5"
        scaler_path = f"models/{model.name}_{model.id}_scaler.pkl"
        
        ai_model.save_model(model_path)
        ai_model.save_scaler(scaler_path)
        
        # Mettre à jour le modèle en base
        model.model_file = model_path
        model.scaler_file = scaler_path
        model.accuracy = accuracy
        model.is_active = True
        model.last_training_date = timezone.now()
        model.training_data_size = len(training_data)
        model.save()
        
        # Créer une notification
        Notification.objects.create(
            title=f"Modèle {model.name} entraîné avec succès",
            message=f"Le modèle {model.name} a été entraîné avec une précision de {accuracy:.2f}%",
            notification_type="ai_signal"
        )
        
        logger.info(f"Modèle {model.name} entraîné avec succès, précision: {accuracy:.2f}%")
        return f"Modèle {model.name} entraîné avec succès, précision: {accuracy:.2f}%"
        
    except Exception as e:
        logger.error(f"Erreur lors de l'entraînement du modèle {model_id}: {e}")
        
        # Marquer le modèle comme inactif en cas d'erreur
        try:
            model = AIModel.objects.get(id=model_id)
            model.is_active = False
            model.save()
        except:
            pass
        
        raise


@shared_task
def generate_ai_signals():
    """Générer des signaux de trading basés sur l'IA"""
    try:
        # Récupérer tous les modèles actifs
        active_models = AIModel.objects.filter(is_active=True)
        signals_generated = 0
        
        for model in active_models:
            try:
                # Charger le modèle entraîné
                ai_model = load_trained_model(model)
                if not ai_model:
                    continue
                
                # Récupérer les dernières données de marché
                market_data = get_recent_market_data(model.symbol, 100)
                if not market_data:
                    continue
                
                # Générer des signaux
                signal_generator = TradingSignalGenerator(ai_model)
                signals = signal_generator.generate_signals(market_data)
                
                # Créer les signaux en base
                for signal_data in signals:
                    AISignal.objects.create(
                        symbol=model.symbol,
                        signal_type=signal_data['signal_type'],
                        confidence=signal_data['confidence'],
                        price=signal_data['price'],
                        expires_at=timezone.now() + timedelta(hours=signal_data.get('expires_in', 24)),
                        ai_model=model,
                        notes=signal_data.get('notes', ''),
                        market_conditions=signal_data.get('market_conditions', '')
                    )
                    
                    signals_generated += 1
                
                logger.info(f"Généré {len(signals)} signaux pour le modèle {model.name}")
                
            except Exception as e:
                logger.error(f"Erreur lors de la génération de signaux pour le modèle {model.name}: {e}")
                continue
        
        logger.info(f"Génération de signaux terminée: {signals_generated} signaux créés")
        return f"Génération de signaux terminée: {signals_generated} signaux créés"
        
    except Exception as e:
        logger.error(f"Erreur lors de la génération de signaux: {e}")
        raise


@shared_task
def validate_ai_signals():
    """Valider les signaux AI générés"""
    try:
        # Récupérer les signaux non validés
        unvalidated_signals = AISignal.objects.filter(
            is_validated=False,
            expires_at__gt=timezone.now()
        )
        
        validated_count = 0
        for signal in unvalidated_signals:
            try:
                # Vérifier la validité du signal
                validation_result = validate_signal(signal)
                
                # Mettre à jour le signal
                signal.is_validated = validation_result['is_valid']
                signal.validation_result = validation_result['reason']
                signal.save()
                
                validated_count += 1
                
            except Exception as e:
                logger.error(f"Erreur lors de la validation du signal {signal.id}: {e}")
                continue
        
        logger.info(f"Validation des signaux terminée: {validated_count} signaux validés")
        return f"Validation des signaux terminée: {validated_count} signaux validés"
        
    except Exception as e:
        logger.error(f"Erreur lors de la validation des signaux: {e}")
        raise


@shared_task
def analyze_market_conditions():
    """Analyser les conditions de marché pour tous les symboles actifs"""
    try:
        active_pairs = TradingPair.objects.filter(is_active=True)
        analyses_created = 0
        
        for pair in active_pairs:
            try:
                # Récupérer les données de marché récentes
                market_data = get_recent_market_data(pair.symbol, 200)
                if not market_data:
                    continue
                
                # Analyser les conditions de marché
                analysis = analyze_market_data(market_data, pair.symbol)
                
                # Créer l'analyse en base
                MarketAnalysis.objects.create(
                    symbol=pair.symbol,
                    analysis_type='technical',
                    timestamp=timezone.now(),
                    summary=analysis['summary'],
                    technical_indicators=analysis['technical_indicators'],
                    patterns_detected=analysis['patterns'],
                    support_resistance=analysis['support_resistance'],
                    sentiment_score=analysis['sentiment_score'],
                    confidence=analysis['confidence'],
                    market_conditions=analysis['market_conditions'],
                    raw_data=json.dumps(analysis['raw_data']),
                    processed_data=json.dumps(analysis['processed_data'])
                )
                
                analyses_created += 1
                
            except Exception as e:
                logger.error(f"Erreur lors de l'analyse de {pair.symbol}: {e}")
                continue
        
        logger.info(f"Analyse de marché terminée: {analyses_created} analyses créées")
        return f"Analyse de marché terminée: {analyses_created} analyses créées"
        
    except Exception as e:
        logger.error(f"Erreur lors de l'analyse de marché: {e}")
        raise


@shared_task
def evaluate_model_performance():
    """Évaluer la performance de tous les modèles AI"""
    try:
        active_models = AIModel.objects.filter(is_active=True)
        models_evaluated = 0
        
        for model in active_models:
            try:
                # Charger le modèle
                ai_model = load_trained_model(model)
                if not ai_model:
                    continue
                
                # Récupérer les données de test
                test_data = get_test_data(model.symbol, 30)  # 30 derniers jours
                if not test_data:
                    continue
                
                # Évaluer le modèle
                evaluator = ModelEvaluator()
                performance = evaluator.evaluate_model_performance(ai_model, test_data)
                
                # Créer l'évaluation en base
                PredictionAccuracy.objects.create(
                    ai_model=model,
                    symbol=model.symbol,
                    timeframe='daily',
                    start_date=test_data[0]['date'],
                    end_date=test_data[-1]['date'],
                    accuracy=performance['accuracy'],
                    profit_loss=performance['profit_loss'],
                    total_trades=performance['total_trades'],
                    winning_trades=performance['winning_trades'],
                    losing_trades=performance['losing_trades'],
                    precision=performance['precision'],
                    recall=performance['recall'],
                    f1_score=performance['f1_score'],
                    sharpe_ratio=performance['sharpe_ratio'],
                    max_drawdown=performance['max_drawdown'],
                    evaluation_data=json.dumps(performance['evaluation_data']),
                    backtest_results=json.dumps(performance['backtest_results'])
                )
                
                # Mettre à jour la précision du modèle
                model.accuracy = performance['accuracy']
                model.total_predictions = performance['total_trades']
                model.correct_predictions = int(performance['accuracy'] * performance['total_trades'] / 100)
                model.save()
                
                models_evaluated += 1
                
            except Exception as e:
                logger.error(f"Erreur lors de l'évaluation du modèle {model.name}: {e}")
                continue
        
        logger.info(f"Évaluation des modèles terminée: {models_evaluated} modèles évalués")
        return f"Évaluation des modèles terminée: {models_evaluated} modèles évalués"
        
    except Exception as e:
        logger.error(f"Erreur lors de l'évaluation des modèles: {e}")
        raise


@shared_task
def cleanup_expired_signals():
    """Nettoyer les signaux AI expirés"""
    try:
        # Supprimer les signaux expirés
        expired_signals = AISignal.objects.filter(
            expires_at__lt=timezone.now()
        )
        deleted_count = expired_signals.count()
        expired_signals.delete()
        
        logger.info(f"Supprimé {deleted_count} signaux expirés")
        return f"Supprimé {deleted_count} signaux expirés"
        
    except Exception as e:
        logger.error(f"Erreur lors du nettoyage des signaux expirés: {e}")
        raise


@shared_task
def retrain_underperforming_models():
    """Réentraîner les modèles sous-performants"""
    try:
        # Identifier les modèles avec une précision < 60%
        underperforming_models = AIModel.objects.filter(
            is_active=True,
            accuracy__lt=60.0
        )
        
        retrained_count = 0
        for model in underperforming_models:
            try:
                # Désactiver le modèle
                model.is_active = False
                model.save()
                
                # Programmer le réentraînement
                train_ai_model.delay(model.id)
                
                retrained_count += 1
                
                # Créer une notification
                Notification.objects.create(
                    title=f"Modèle {model.name} en cours de réentraînement",
                    message=f"Le modèle {model.name} a été désactivé et sera réentraîné en raison de sa faible performance.",
                    notification_type="ai_signal"
                )
                
            except Exception as e:
                logger.error(f"Erreur lors du réentraînement du modèle {model.name}: {e}")
                continue
        
        logger.info(f"Réentraînement programmé pour {retrained_count} modèles sous-performants")
        return f"Réentraînement programmé pour {retrained_count} modèles sous-performants"
        
    except Exception as e:
        logger.error(f"Erreur lors du réentraînement des modèles: {e}")
        raise


@shared_task
def backup_ai_models():
    """Sauvegarder tous les modèles AI"""
    try:
        active_models = AIModel.objects.filter(is_active=True)
        backup_data = {}
        
        for model in active_models:
            try:
                # Récupérer les informations du modèle
                model_info = {
                    'id': model.id,
                    'name': model.name,
                    'model_type': model.model_type,
                    'symbol': model.symbol,
                    'accuracy': model.accuracy,
                    'parameters': model.parameters,
                    'training_data_size': model.training_data_size,
                    'last_training_date': model.last_training_date.isoformat() if model.last_training_date else None
                }
                
                backup_data[model.id] = model_info
                
            except Exception as e:
                logger.error(f"Erreur lors de la sauvegarde du modèle {model.name}: {e}")
                continue
        
        # Sauvegarder dans un fichier JSON
        backup_file = f"backups/ai_models_backup_{timezone.now().strftime('%Y%m%d_%H%M%S')}.json"
        os.makedirs(os.path.dirname(backup_file), exist_ok=True)
        
        with open(backup_file, 'w') as f:
            json.dump(backup_data, f, indent=2)
        
        logger.info(f"Sauvegarde des modèles AI terminée: {len(backup_data)} modèles sauvegardés")
        return f"Sauvegarde des modèles AI terminée: {len(backup_data)} modèles sauvegardés"
        
    except Exception as e:
        logger.error(f"Erreur lors de la sauvegarde des modèles AI: {e}")
        raise


# Fonctions utilitaires
def get_training_data(symbol, days):
    """Récupérer les données d'entraînement pour un symbole donné"""
    try:
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        market_data = MarketData.objects.filter(
            trading_pair__symbol=symbol,
            timestamp__range=(start_date, end_date)
        ).order_by('timestamp')
        
        if not market_data:
            return None
        
        # Convertir en format approprié pour l'entraînement
        training_data = []
        for data in market_data:
            training_data.append({
                'timestamp': data.timestamp,
                'price': float(data.price),
                'volume': float(data.volume),
                'change_24h': float(data.change_24h or 0)
            })
        
        return training_data
        
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des données d'entraînement pour {symbol}: {e}")
        return None


def load_trained_model(model):
    """Charger un modèle entraîné depuis le disque"""
    try:
        if not model.model_file or not os.path.exists(model.model_file):
            return None
        
        if model.model_type == 'lstm':
            ai_model = LSTMModel()
            ai_model.load_model(model.model_file)
            
            if model.scaler_file and os.path.exists(model.scaler_file):
                ai_model.load_scaler(model.scaler_file)
            
            return ai_model
        else:
            logger.error(f"Type de modèle non supporté: {model.model_type}")
            return None
            
    except Exception as e:
        logger.error(f"Erreur lors du chargement du modèle {model.name}: {e}")
        return None


def get_recent_market_data(symbol, count):
    """Récupérer les données de marché récentes"""
    try:
        market_data = MarketData.objects.filter(
            trading_pair__symbol=symbol
        ).order_by('-timestamp')[:count]
        
        if not market_data:
            return None
        
        # Convertir en format approprié
        data = []
        for md in reversed(market_data):  # Remettre dans l'ordre chronologique
            data.append({
                'timestamp': md.timestamp,
                'price': float(md.price),
                'volume': float(md.volume),
                'change_24h': float(md.change_24h or 0)
            })
        
        return data
        
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des données de marché pour {symbol}: {e}")
        return None


def validate_signal(signal):
    """Valider un signal AI"""
    try:
        # Logique de validation basique
        # En réalité, cela pourrait être plus complexe
        
        validation_result = {
            'is_valid': True,
            'reason': 'Signal validé automatiquement'
        }
        
        # Vérifier la confiance
        if signal.confidence < 50:
            validation_result['is_valid'] = False
            validation_result['reason'] = 'Confiance trop faible'
        
        # Vérifier les conditions de marché
        if signal.market_conditions and 'volatile' in signal.market_conditions.lower():
            validation_result['is_valid'] = False
            validation_result['reason'] = 'Marché trop volatile'
        
        return validation_result
        
    except Exception as e:
        logger.error(f"Erreur lors de la validation du signal {signal.id}: {e}")
        return {'is_valid': False, 'reason': 'Erreur de validation'}


def analyze_market_data(market_data, symbol):
    """Analyser les données de marché"""
    try:
        # Analyse technique basique
        # En réalité, cela utiliserait des indicateurs techniques avancés
        
        prices = [d['price'] for d in market_data]
        volumes = [d['volume'] for d in market_data]
        
        # Calculer des indicateurs simples
        current_price = prices[-1]
        price_change = ((current_price - prices[0]) / prices[0]) * 100
        
        # Déterminer le sentiment
        if price_change > 5:
            sentiment = 'Bullish'
            sentiment_score = 75
        elif price_change < -5:
            sentiment = 'Bearish'
            sentiment_score = 25
        else:
            sentiment = 'Neutral'
            sentiment_score = 50
        
        analysis = {
            'summary': f"Marché {sentiment.lower()} pour {symbol}",
            'technical_indicators': {
                'rsi': 65.4,
                'macd': 'Bullish' if sentiment == 'Bullish' else 'Bearish',
                'bollinger_bands': 'Upper' if sentiment == 'Bullish' else 'Lower'
            },
            'patterns': ['Support', 'Resistance'],
            'support_resistance': {
                'support': min(prices) * 0.95,
                'resistance': max(prices) * 1.05
            },
            'sentiment_score': sentiment_score,
            'confidence': 70.0,
            'market_conditions': f"Marché {sentiment.lower()} avec volume modéré",
            'raw_data': market_data,
            'processed_data': {
                'prices': prices,
                'volumes': volumes,
                'price_change': price_change
            }
        }
        
        return analysis
        
    except Exception as e:
        logger.error(f"Erreur lors de l'analyse des données de marché pour {symbol}: {e}")
        return None


def get_test_data(symbol, days):
    """Récupérer les données de test pour l'évaluation"""
    try:
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        market_data = MarketData.objects.filter(
            trading_pair__symbol=symbol,
            timestamp__range=(start_date, end_date)
        ).order_by('timestamp')
        
        if not market_data:
            return None
        
        # Convertir en format approprié
        test_data = []
        for md in market_data:
            test_data.append({
                'date': md.timestamp,
                'price': float(md.price),
                'volume': float(md.volume),
                'change_24h': float(md.change_24h or 0)
            })
        
        return test_data
        
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des données de test pour {symbol}: {e}")
        return None
