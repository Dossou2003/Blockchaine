"""
Moteur IA pour la prédiction des marchés financiers
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import accuracy_score, classification_report
import tensorflow as tf
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import LSTM, Dense, Dropout, Conv1D, MaxPooling1D, Flatten
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
import ta
import joblib
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class TechnicalIndicators:
    """Classe pour calculer les indicateurs techniques"""
    
    @staticmethod
    def calculate_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculer le RSI (Relative Strength Index)"""
        return ta.momentum.RSIIndicator(prices, window=period).rsi()
    
    @staticmethod
    def calculate_macd(prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculer le MACD"""
        macd = ta.trend.MACD(prices, window_fast=fast, window_slow=slow, window_sign=signal)
        return macd.macd(), macd.macd_signal(), macd.macd_diff()
    
    @staticmethod
    def calculate_bollinger_bands(prices: pd.Series, period: int = 20, std: int = 2) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Calculer les bandes de Bollinger"""
        bb = ta.volatility.BollingerBands(prices, window=period, window_dev=std)
        return bb.bollinger_hband(), bb.bollinger_mavg(), bb.bollinger_lband()
    
    @staticmethod
    def calculate_ema(prices: pd.Series, period: int) -> pd.Series:
        """Calculer l'EMA (Exponential Moving Average)"""
        return ta.trend.EMAIndicator(prices, window=period).ema_indicator()
    
    @staticmethod
    def calculate_sma(prices: pd.Series, period: int) -> pd.Series:
        """Calculer la SMA (Simple Moving Average)"""
        return ta.trend.SMAIndicator(prices, window=period).sma_indicator()
    
    @staticmethod
    def calculate_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """Calculer tous les indicateurs techniques"""
        df = df.copy()
        
        # RSI
        df['rsi'] = TechnicalIndicators.calculate_rsi(df['close'])
        
        # MACD
        df['macd'], df['macd_signal'], df['macd_histogram'] = TechnicalIndicators.calculate_macd(df['close'])
        
        # Bollinger Bands
        df['bb_upper'], df['bb_middle'], df['bb_lower'] = TechnicalIndicators.calculate_bollinger_bands(df['close'])
        
        # Moving Averages
        df['ema_20'] = TechnicalIndicators.calculate_ema(df['close'], 20)
        df['ema_50'] = TechnicalIndicators.calculate_ema(df['close'], 50)
        df['sma_200'] = TechnicalIndicators.calculate_sma(df['close'], 200)
        
        # Volume indicators
        df['volume_sma'] = TechnicalIndicators.calculate_sma(df['volume'], 20)
        df['volume_ratio'] = df['volume'] / df['volume_sma']
        
        # Price changes
        df['price_change'] = df['close'].pct_change()
        df['price_change_ma'] = df['price_change'].rolling(window=20).mean()
        
        # Volatility
        df['volatility'] = df['price_change'].rolling(window=20).std()
        
        return df


class LSTMModel:
    """Modèle LSTM pour la prédiction des prix"""
    
    def __init__(self, sequence_length: int = 60, features: int = 20):
        self.sequence_length = sequence_length
        self.features = features
        self.model = None
        self.scaler = MinMaxScaler()
        self.is_trained = False
    
    def prepare_data(self, df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Préparer les données pour l'entraînement LSTM"""
        # Sélectionner les features
        feature_columns = [
            'open', 'high', 'low', 'close', 'volume',
            'rsi', 'macd', 'macd_signal', 'macd_histogram',
            'bb_upper', 'bb_middle', 'bb_lower',
            'ema_20', 'ema_50', 'sma_200',
            'volume_ratio', 'price_change', 'price_change_ma', 'volatility'
        ]
        
        # Filtrer les colonnes disponibles
        available_features = [col for col in feature_columns if col in df.columns]
        data = df[available_features].fillna(method='ffill').fillna(0)
        
        # Normaliser les données
        scaled_data = self.scaler.fit_transform(data)
        
        X, y = [], []
        for i in range(self.sequence_length, len(scaled_data)):
            X.append(scaled_data[i-self.sequence_length:i])
            # Prédire la direction du prix (1 si hausse, 0 si baisse)
            price_change = df['close'].iloc[i] - df['close'].iloc[i-1]
            y.append(1 if price_change > 0 else 0)
        
        return np.array(X), np.array(y)
    
    def build_model(self):
        """Construire le modèle LSTM"""
        self.model = Sequential([
            LSTM(units=50, return_sequences=True, input_shape=(self.sequence_length, self.features)),
            Dropout(0.2),
            LSTM(units=50, return_sequences=True),
            Dropout(0.2),
            LSTM(units=50),
            Dropout(0.2),
            Dense(units=25),
            Dense(units=1, activation='sigmoid')
        ])
        
        self.model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
    
    def train(self, df: pd.DataFrame, epochs: int = 100, batch_size: int = 32, validation_split: float = 0.2):
        """Entraîner le modèle"""
        if self.model is None:
            self.build_model()
        
        # Préparer les données
        X, y = self.prepare_data(df)
        
        if len(X) == 0:
            logger.error("Pas assez de données pour l'entraînement")
            return
        
        # Callbacks
        callbacks = [
            EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
            ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5, min_lr=0.0001)
        ]
        
        # Entraînement
        history = self.model.fit(
            X, y,
            epochs=epochs,
            batch_size=batch_size,
            validation_split=validation_split,
            callbacks=callbacks,
            verbose=1
        )
        
        self.is_trained = True
        logger.info(f"Modèle entraîné avec {len(X)} échantillons")
        return history
    
    def predict(self, df: pd.DataFrame) -> np.ndarray:
        """Faire des prédictions"""
        if not self.is_trained:
            raise ValueError("Le modèle doit être entraîné avant de faire des prédictions")
        
        # Préparer les données
        feature_columns = [
            'open', 'high', 'low', 'close', 'volume',
            'rsi', 'macd', 'macd_signal', 'macd_histogram',
            'bb_upper', 'bb_middle', 'bb_lower',
            'ema_20', 'ema_50', 'sma_200',
            'volume_ratio', 'price_change', 'price_change_ma', 'volatility'
        ]
        
        available_features = [col for col in feature_columns if col in df.columns]
        data = df[available_features].fillna(method='ffill').fillna(0)
        
        # Normaliser
        scaled_data = self.scaler.transform(data)
        
        # Préparer la séquence
        if len(scaled_data) < self.sequence_length:
            raise ValueError(f"Pas assez de données. Nécessaire: {self.sequence_length}, Disponible: {len(scaled_data)}")
        
        X = scaled_data[-self.sequence_length:].reshape(1, self.sequence_length, -1)
        
        # Prédiction
        predictions = self.model.predict(X)
        return predictions[0]
    
    def save_model(self, filepath: str):
        """Sauvegarder le modèle"""
        if self.model is not None:
            self.model.save(filepath)
            # Sauvegarder le scaler
            scaler_path = filepath.replace('.h5', '_scaler.pkl')
            joblib.dump(self.scaler, scaler_path)
    
    def load_model(self, filepath: str):
        """Charger le modèle"""
        self.model = load_model(filepath)
        # Charger le scaler
        scaler_path = filepath.replace('.h5', '_scaler.pkl')
        if os.path.exists(scaler_path):
            self.scaler = joblib.load(scaler_path)
        self.is_trained = True


class TradingSignalGenerator:
    """Générateur de signaux de trading basé sur l'IA"""
    
    def __init__(self, model_path: str = None):
        self.model = LSTMModel()
        if model_path and os.path.exists(model_path):
            self.model.load_model(model_path)
    
    def generate_signal(self, df: pd.DataFrame, confidence_threshold: float = 0.7) -> Dict:
        """Générer un signal de trading"""
        try:
            # Calculer les indicateurs techniques
            df_with_indicators = TechnicalIndicators.calculate_all_indicators(df)
            
            # Faire la prédiction
            prediction = self.model.predict(df_with_indicators)
            confidence = float(prediction[0])
            
            # Déterminer le type de signal
            if confidence > confidence_threshold:
                signal_type = 'buy'
                signal_strength = 'strong'
            elif confidence > 0.6:
                signal_type = 'buy'
                signal_strength = 'moderate'
            elif confidence < (1 - confidence_threshold):
                signal_type = 'sell'
                signal_strength = 'strong'
            elif confidence < 0.4:
                signal_type = 'sell'
                signal_strength = 'moderate'
            else:
                signal_type = 'hold'
                signal_strength = 'neutral'
            
            # Analyser les conditions du marché
            market_conditions = self._analyze_market_conditions(df_with_indicators)
            
            signal = {
                'signal_type': signal_type,
                'confidence': confidence,
                'signal_strength': signal_strength,
                'price_at_signal': float(df['close'].iloc[-1]),
                'timestamp': datetime.now().isoformat(),
                'market_conditions': market_conditions,
                'technical_indicators': {
                    'rsi': float(df_with_indicators['rsi'].iloc[-1]) if 'rsi' in df_with_indicators.columns else None,
                    'macd': float(df_with_indicators['macd'].iloc[-1]) if 'macd' in df_with_indicators.columns else None,
                    'bb_position': self._get_bollinger_position(df_with_indicators),
                    'trend': self._get_trend_direction(df_with_indicators)
                }
            }
            
            return signal
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du signal: {e}")
            return {
                'signal_type': 'hold',
                'confidence': 0.5,
                'signal_strength': 'neutral',
                'error': str(e)
            }
    
    def _analyze_market_conditions(self, df: pd.DataFrame) -> Dict:
        """Analyser les conditions du marché"""
        latest = df.iloc[-1]
        
        conditions = {
            'trend': 'neutral',
            'volatility': 'normal',
            'volume': 'normal',
            'momentum': 'neutral'
        }
        
        # Analyse de la tendance
        if 'ema_20' in df.columns and 'ema_50' in df.columns:
            if latest['ema_20'] > latest['ema_50']:
                conditions['trend'] = 'bullish'
            elif latest['ema_20'] < latest['ema_50']:
                conditions['trend'] = 'bearish'
        
        # Analyse de la volatilité
        if 'volatility' in df.columns:
            vol_mean = df['volatility'].mean()
            if latest['volatility'] > vol_mean * 1.5:
                conditions['volatility'] = 'high'
            elif latest['volatility'] < vol_mean * 0.5:
                conditions['volatility'] = 'low'
        
        # Analyse du volume
        if 'volume_ratio' in df.columns:
            if latest['volume_ratio'] > 1.5:
                conditions['volume'] = 'high'
            elif latest['volume_ratio'] < 0.5:
                conditions['volume'] = 'low'
        
        # Analyse du momentum
        if 'rsi' in df.columns:
            if latest['rsi'] > 70:
                conditions['momentum'] = 'overbought'
            elif latest['rsi'] < 30:
                conditions['momentum'] = 'oversold'
        
        return conditions
    
    def _get_bollinger_position(self, df: pd.DataFrame) -> str:
        """Obtenir la position relative au prix par rapport aux bandes de Bollinger"""
        if 'bb_upper' in df.columns and 'bb_lower' in df.columns and 'close' in df.columns:
            latest_close = df['close'].iloc[-1]
            bb_upper = df['bb_upper'].iloc[-1]
            bb_lower = df['bb_lower'].iloc[-1]
            
            if latest_close > bb_upper:
                return 'above_upper'
            elif latest_close < bb_lower:
                return 'below_lower'
            else:
                return 'between_bands'
        return 'unknown'
    
    def _get_trend_direction(self, df: pd.DataFrame) -> str:
        """Obtenir la direction de la tendance"""
        if 'ema_20' in df.columns and 'ema_50' in df.columns:
            ema_20_slope = df['ema_20'].diff().iloc[-5:].mean()
            ema_50_slope = df['ema_50'].diff().iloc[-5:].mean()
            
            if ema_20_slope > 0 and ema_50_slope > 0:
                return 'strong_bullish'
            elif ema_20_slope > 0:
                return 'bullish'
            elif ema_20_slope < 0 and ema_50_slope < 0:
                return 'strong_bearish'
            elif ema_20_slope < 0:
                return 'bearish'
            else:
                return 'sideways'
        return 'unknown'


class ModelEvaluator:
    """Évaluateur de performance des modèles IA"""
    
    @staticmethod
    def evaluate_model(model: LSTMModel, test_df: pd.DataFrame) -> Dict:
        """Évaluer la performance d'un modèle"""
        try:
            # Préparer les données de test
            X_test, y_test = model.prepare_data(test_df)
            
            if len(X_test) == 0:
                return {"error": "Pas assez de données de test"}
            
            # Prédictions
            y_pred_proba = model.model.predict(X_test)
            y_pred = (y_pred_proba > 0.5).astype(int)
            
            # Métriques
            accuracy = accuracy_score(y_test, y_pred)
            classification_rep = classification_report(y_test, y_pred, output_dict=True)
            
            # Calculer le profit simulé
            simulated_profit = ModelEvaluator._calculate_simulated_profit(
                test_df, y_pred, y_pred_proba
            )
            
            results = {
                'accuracy': accuracy,
                'classification_report': classification_rep,
                'total_predictions': len(y_test),
                'correct_predictions': int(accuracy * len(y_test)),
                'simulated_profit': simulated_profit,
                'profit_per_trade': simulated_profit / len(y_test) if len(y_test) > 0 else 0
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Erreur lors de l'évaluation du modèle: {e}")
            return {"error": str(e)}
    
    @staticmethod
    def _calculate_simulated_profit(df: pd.DataFrame, predictions: np.ndarray, probabilities: np.ndarray) -> float:
        """Calculer le profit simulé basé sur les prédictions"""
        if len(predictions) == 0:
            return 0.0
        
        # Utiliser seulement les prédictions avec une confiance élevée (>0.7)
        high_confidence_mask = (probabilities > 0.7) | (probabilities < 0.3)
        filtered_predictions = predictions[high_confidence_mask]
        
        if len(filtered_predictions) == 0:
            return 0.0
        
        # Calculer les profits
        profits = []
        for i, pred in enumerate(filtered_predictions):
            if i + 1 < len(df):
                current_price = df['close'].iloc[i]
                next_price = df['close'].iloc[i + 1]
                
                if pred == 1:  # Prédiction de hausse
                    profit = (next_price - current_price) / current_price
                else:  # Prédiction de baisse
                    profit = (current_price - next_price) / current_price
                
                profits.append(profit)
        
        return sum(profits) if profits else 0.0
