import logging
from typing import Dict, Optional
from dataclasses import dataclass
from enum import Enum
import time

logger = logging.getLogger(__name__)

class TradingSignal(Enum):
    """أنواع إشارات التداول"""
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"

@dataclass
class TradeDecision:
    """قرار التداول"""
    signal: TradingSignal
    confidence: float
    entry_price: float
    stop_loss: float
    take_profit: float
    position_size: float
    reason: str

class TradingStrategy:
    """استراتيجية التداول الذكية"""
    
    def __init__(self, initial_capital: float, risk_per_trade: float = 0.02):
        self.initial_capital = initial_capital
        self.risk_per_trade = risk_per_trade
        self.current_balance = initial_capital
        self.open_positions = []
        self.closed_trades = []
        self.daily_trades = 0
        self.daily_loss = 0
    
    def calculate_position_size(self, current_price: float, stop_loss: float) -> float:
        """حساب حجم المركز بناءً على إدارة المخاطر"""
        risk_amount = self.current_balance * self.risk_per_trade
        price_difference = abs(current_price - stop_loss)
        
        if price_difference == 0:
            return 0
        
        position_size = risk_amount / price_difference
        return position_size
    
    def momentum_strategy(self, prediction: Dict, indicators: Dict, 
                         current_price: float) -> TradeDecision:
        """استراتيجية الزخم (Momentum)
        
        تستخدم: المؤشرات الفنية والتنبؤات
        """
        signal = TradingSignal.HOLD
        confidence = 0.0
        reason = ""
        
        try:
            # حساب درجات المؤشرات
            rsi = indicators.get('rsi', 50)
            macd = indicators.get('macd', 0)
            bb_upper = indicators.get('bb_upper', current_price)
            bb_lower = indicators.get('bb_lower', current_price)
            sma_14 = indicators.get('sma_14', current_price)
            
            buy_score = 0
            sell_score = 0
            
            # تحليل RSI
            if rsi < 30:
                buy_score += 2
                reason += "RSI منخفض (فرصة شراء) | "
            elif rsi > 70:
                sell_score += 2
                reason += "RSI مرتفع (فرصة بيع) | "
            
            # تحليل MACD
            if macd > 0:
                buy_score += 1
                reason += "MACD موجب | "
            else:
                sell_score += 1
                reason += "MACD سالب | "
            
            # تحليل Bollinger Bands
            if current_price < bb_lower:
                buy_score += 2
                reason += "السعر تحت النطاق السفلي | "
            elif current_price > bb_upper:
                sell_score += 2
                reason += "السعر فوق النطاق العلوي | "
            
            # تحليل SMA
            if current_price > sma_14:
                buy_score += 1
                reason += "السعر فوق SMA14 | "
            else:
                sell_score += 1
                reason += "السعر تحت SMA14 | "
            
            # تحليل التنبؤ
            if prediction['signal'] == 'buy':
                buy_score += 2
            elif prediction['signal'] == 'sell':
                sell_score += 2
            
            # تحديد الإشارة
            if buy_score > sell_score and buy_score >= 4:
                signal = TradingSignal.BUY
                confidence = min(buy_score / 10, 1.0)
            elif sell_score > buy_score and sell_score >= 4:
                signal = TradingSignal.SELL
                confidence = min(sell_score / 10, 1.0)
            else:
                signal = TradingSignal.HOLD
                confidence = 0.0
            
        except Exception as e:
            logger.error(f"❌ خطأ في استراتيجية الزخم: {e}")
            signal = TradingSignal.HOLD
        
        # حساب المستويات
        if signal != TradingSignal.HOLD:
            atr = indicators.get('atr', current_price * 0.01)
            
            if signal == TradingSignal.BUY:
                stop_loss = current_price - (atr * 2)
                take_profit = current_price + (atr * 3)
            else:  # SELL
                stop_loss = current_price + (atr * 2)
                take_profit = current_price - (atr * 3)
            
            position_size = self.calculate_position_size(current_price, stop_loss)
        else:
            stop_loss = current_price
            take_profit = current_price
            position_size = 0
        
        return TradeDecision(
            signal=signal,
            confidence=confidence,
            entry_price=current_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            position_size=position_size,
            reason=reason.rstrip(" | ") or "لا توجد إشارة واضحة"
        )
    
    def mean_reversion_strategy(self, indicators: Dict, 
                               current_price: float) -> TradeDecision:
        """استراتيجية العودة للمتوسط (Mean Reversion)
        
        تستخدم: عودة السعر إلى المتوسط المتحرك
        """
        signal = TradingSignal.HOLD
        confidence = 0.0
        reason = ""
        
        try:
            sma_7 = indicators.get('sma_7', current_price)
            sma_14 = indicators.get('sma_14', current_price)
            sma_30 = indicators.get('sma_30', current_price)
            
            # حساب البعد عن المتوسط
            distance_from_sma14 = ((current_price - sma_14) / sma_14) * 100
            
            if distance_from_sma14 < -2:  # السعر أقل من المتوسط بـ 2%
                signal = TradingSignal.BUY
                confidence = min(abs(distance_from_sma14) / 5, 1.0)
                reason = f"السعر انخفض عن المتوسط بنسبة {abs(distance_from_sma14):.2f}%"
            elif distance_from_sma14 > 2:  # السعر أعلى من المتوسط بـ 2%
                signal = TradingSignal.SELL
                confidence = min(distance_from_sma14 / 5, 1.0)
                reason = f"السعر ارتفع عن المتوسط بنسبة {distance_from_sma14:.2f}%"
            
        except Exception as e:
            logger.error(f"❌ خطأ في استراتيجية العودة للمتوسط: {e}")
        
        atr = indicators.get('atr', current_price * 0.01)
        
        if signal == TradingSignal.BUY:
            stop_loss = current_price - atr
            take_profit = sma_14 + (atr * 0.5)
        elif signal == TradingSignal.SELL:
            stop_loss = current_price + atr
            take_profit = sma_14 - (atr * 0.5)
        else:
            stop_loss = current_price
            take_profit = current_price
        
        position_size = self.calculate_position_size(current_price, stop_loss) if signal != TradingSignal.HOLD else 0
        
        return TradeDecision(
            signal=signal,
            confidence=confidence,
            entry_price=current_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            position_size=position_size,
            reason=reason or "لا توجد إشارة واضحة"
        )
    
    def risk_management_filter(self, decision: TradeDecision, 
                               open_positions_count: int,
                               daily_trades: int,
                               max_trades: int,
                               max_daily_loss: float) -> bool:
        """تصفية القرار بناءً على إدارة المخاطر"""
        
        # التحقق من الحد الأقصى للصفقات اليومية
        if daily_trades >= max_trades:
            logger.warning(f"⚠️ تم الوصول للحد الأقصى للصفقات اليومية ({max_trades})")
            return False
        
        # التحقق من الخسارة اليومية
        if self.daily_loss > (self.initial_capital * max_daily_loss):
            logger.warning(f"⚠️ تم تجاوز حد الخسارة اليومية")
            return False
        
        # التحقق من حد الثقة
        if decision.confidence < 0.5:
            return False
        
        # التحقق من وجود مراكز مفتوحة كثيرة
        if open_positions_count >= 3:
            logger.warning("⚠️ عدد المراكز المفتوحة كبير جداً")
            return False
        
        return True
    
    def execute_trade(self, decision: TradeDecision) -> Dict:
        """تنفيذ عملية التداول"""
        trade_info = {
            'timestamp': time.time(),
            'signal': decision.signal.value,
            'entry_price': decision.entry_price,
            'stop_loss': decision.stop_loss,
            'take_profit': decision.take_profit,
            'position_size': decision.position_size,
            'reason': decision.reason,
            'executed': False
        }
        
        return trade_info
