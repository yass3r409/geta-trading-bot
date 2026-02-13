import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
import logging
from typing import Dict, Tuple, List
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class MarketAnalyzer:
    """محلل السوق والتنبؤ بالأسعار"""
    
    def __init__(self):
        self.scaler = MinMaxScaler(feature_range=(0, 1))
        self.rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.gb_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
        self.is_trained = False
    
    def prepare_features(self, df: pd.DataFrame) -> np.ndarray:
        """تحضير الميزات للنموذج"""
        features = []
        
        # الأسعار
        df['sma_7'] = df['close'].rolling(7).mean()
        df['sma_14'] = df['close'].rolling(14).mean()
        df['sma_30'] = df['close'].rolling(30).mean()
        
        # التقلب
        df['volatility'] = df['close'].rolling(14).std()
        
        # معدل التغير
        df['roc'] = df['close'].pct_change(periods=10)
        
        # القوة النسبية (RSI)
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # حجم التداول
        df['volume_sma'] = df['volume'].rolling(20).mean()
        
        # Bollinger Bands
        df['bb_upper'] = df['sma_14'] + (2 * df['volatility'])
        df['bb_lower'] = df['sma_14'] - (2 * df['volatility'])
        
        # العائد اللوغاريتمي
        df['log_return'] = np.log(df['close'] / df['close'].shift(1))
        
        feature_cols = ['sma_7', 'sma_14', 'sma_30', 'volatility', 'roc', 
                       'rsi', 'volume_sma', 'bb_upper', 'bb_lower', 'log_return']
        
        # إزالة الصفوف الفارغة
        df = df.dropna()
        
        if len(df) > 0:
            features = self.scaler.fit_transform(df[feature_cols])
        
        return features, df
    
    def train_model(self, candlestick_data: List) -> bool:
        """تدريب نموذج التنبؤ"""
        try:
            if len(candlestick_data) < 50:
                logger.warning("⚠️ البيانات المتاحة قليلة للتدريب")
                return False
            
            # تحويل البيانات إلى DataFrame
            df = pd.DataFrame(candlestick_data, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume'
            ])
            
            df['close'] = pd.to_numeric(df['close'])
            df['volume'] = pd.to_numeric(df['volume'])
            df['open'] = pd.to_numeric(df['open'])
            df['high'] = pd.to_numeric(df['high'])
            df['low'] = pd.to_numeric(df['low'])
            
            # تحضير الميزات
            features, df = self.prepare_features(df)
            
            if len(features) < 10:
                logger.warning("❌ لا توجد بيانات كافية للتدريب")
                return False
            
            # الهدف: السعر في الفترة القادمة
            y = df['close'].shift(-1).dropna().values
            X = features[:-1]
            
            if len(X) < len(y):
                X = X[:len(y)]
            else:
                y = y[:len(X)]
            
            # التدريب
            self.rf_model.fit(X, y)
            self.gb_model.fit(X, y)
            self.is_trained = True
            
            logger.info(f"✅ تم تدريب النموذج على {len(X)} عينة")
            return True
        
        except Exception as e:
            logger.error(f"❌ خطأ في التدريب: {e}")
            return False
    
    def predict_next_candle(self, candlestick_data: List) -> Dict:
        """التنبؤ بسعر الشمعة القادمة"""
        try:
            if not self.is_trained:
                logger.warning("⚠️ النموذج لم يتم تدريبه بعد")
                return {'signal': 'neutral', 'confidence': 0}
            
            df = pd.DataFrame(candlestick_data, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume'
            ])
            
            df['close'] = pd.to_numeric(df['close'])
            df['volume'] = pd.to_numeric(df['volume'])
            df['open'] = pd.to_numeric(df['open'])
            df['high'] = pd.to_numeric(df['high'])
            df['low'] = pd.to_numeric(df['low'])
            
            features, df = self.prepare_features(df)
            
            if len(features) == 0:
                return {'signal': 'neutral', 'confidence': 0}
            
            # آخر صف للتنبؤ
            latest_features = features[-1].reshape(1, -1)
            
            # التنبؤ من كلا النموذجين
            rf_prediction = self.rf_model.predict(latest_features)[0]
            gb_prediction = self.gb_model.predict(latest_features)[0]
            
            # التنبؤ المتوسط
            ensemble_prediction = (rf_prediction + gb_prediction) / 2
            current_price = float(df['close'].iloc[-1])
            
            # حساب الإشارة
            price_change_percent = ((ensemble_prediction - current_price) / current_price) * 100
            
            if price_change_percent > 0.5:
                signal = 'buy'
            elif price_change_percent < -0.5:
                signal = 'sell'
            else:
                signal = 'neutral'
            
            # حساب درجة الثقة
            confidence = min(abs(price_change_percent) / 2, 1.0)
            
            return {
                'signal': signal,
                'confidence': confidence,
                'predicted_price': ensemble_prediction,
                'current_price': current_price,
                'change_percent': price_change_percent,
                'rf_prediction': rf_prediction,
                'gb_prediction': gb_prediction
            }
        
        except Exception as e:
            logger.error(f"❌ خطأ في التنبؤ: {e}")
            return {'signal': 'neutral', 'confidence': 0}
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> Dict:
        """حساب المؤشرات الفنية"""
        indicators = {}
        
        try:
            # SMA
            indicators['sma_7'] = float(df['close'].rolling(7).mean().iloc[-1])
            indicators['sma_14'] = float(df['close'].rolling(14).mean().iloc[-1])
            indicators['sma_30'] = float(df['close'].rolling(30).mean().iloc[-1])
            
            # RSI
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            indicators['rsi'] = float(100 - (100 / (1 + rs.iloc[-1])))
            
            # MACD
            exp1 = df['close'].ewm(span=12, adjust=False).mean()
            exp2 = df['close'].ewm(span=26, adjust=False).mean()
            indicators['macd'] = float(exp1.iloc[-1] - exp2.iloc[-1])
            indicators['signal'] = float(exp1.ewm(span=9, adjust=False).mean().iloc[-1] - exp2.ewm(span=9, adjust=False).mean().iloc[-1])
            
            # Bollinger Bands
            sma = df['close'].rolling(20).mean()
            std = df['close'].rolling(20).std()
            indicators['bb_upper'] = float(sma.iloc[-1] + (std.iloc[-1] * 2))
            indicators['bb_middle'] = float(sma.iloc[-1])
            indicators['bb_lower'] = float(sma.iloc[-1] - (std.iloc[-1] * 2))
            
            # ATR
            high_low = df['high'] - df['low']
            high_close = abs(df['high'] - df['close'].shift())
            low_close = abs(df['low'] - df['close'].shift())
            ranges = pd.concat([high_low, high_close, low_close], axis=1)
            true_range = ranges.max(axis=1)
            indicators['atr'] = float(true_range.rolling(14).mean().iloc[-1])
            
        except Exception as e:
            logger.error(f"❌ خطأ في حساب المؤشرات: {e}")
        
        return indicators
