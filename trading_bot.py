#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🤖 بوت التداول الذكي متقدم جداً
يستخدم الذكاء الاصطناعي والتحليل الفني المتقدم

المميزات:
✅ تحليل السوق بالذكاء الاصطناعي
✅ تنبؤ بحركة الأسعار
✅ استراتيجيات متعددة
✅ إدارة المخاطر الذكية
✅ مراقبة السوق 24/7
✅ تنفيذ صفقات تلقائية
"""

import time
import logging
import json
from datetime import datetime, timedelta
import pandas as pd
from typing import Dict, Optional
import sys

# استيراد المكونات
from config import config
from geta_api import GetaAPI
from market_analyzer import MarketAnalyzer
from trading_strategy import TradingStrategy, TradingSignal

# إعداد السجل
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TradingBot:
    """بوت التداول الذكي المتقدم"""
    
    def __init__(self):
        logger.info("=" * 80)
        logger.info("🤖 بوت التداول الذكي - البدء في التهيئة")
        logger.info("=" * 80)
        
        try:
            # التحقق من الإعدادات
            config.validate()
            
            # تهيئة الاتصال بـ API
            self.api = GetaAPI(config.API_KEY, config.API_SECRET)
            logger.info("✅ تم الاتصال بـ API بنجاح")
            
            # تهيئة محلل السوق
            self.analyzer = MarketAnalyzer()
            logger.info("✅ تم تهيئة محلل السوق")
            
            # تهيئة الاستراتيجية
            self.strategy = TradingStrategy(
                initial_capital=config.INITIAL_CAPITAL,
                risk_per_trade=config.RISK_PER_TRADE
            )
            logger.info(f"✅ تم تهيئة الاستراتيجية برأس مال: ${config.INITIAL_CAPITAL}")
            
            # متغيرات الحالة
            self.is_running = False
            self.last_trade_time = None
            self.consecutive_losses = 0
            self.daily_trades = 0
            self.daily_pnl = 0.0
            self.total_pnl = 0.0
            
        except Exception as e:
            logger.error(f"❌ خطأ في التهيئة: {e}")
            sys.exit(1)
    
    def get_market_data(self) -> Optional[Dict]:
        """الحصول على بيانات السوق الحالية"""
        try:
            symbol = config.TRADING_PAIR
            
            # الحصول على الشموع
            candlesticks = self.api.get_candlestick(
                symbol=symbol,
                interval=config.CANDLE_INTERVAL,
                limit=100
            )
            
            # الحصول على السعر الحالي
            ticker = self.api.get_ticker(symbol)
            
            # عمق السوق
            order_book = self.api.get_order_book(symbol)
            
            return {
                'symbol': symbol,
                'candlesticks': candlesticks,
                'current_price': float(ticker.get('last', 0)),
                'bid': float(order_book.get('bids', [[0]])[0][0]) if order_book.get('bids') else 0,
                'ask': float(order_book.get('asks', [[0]])[0][0]) if order_book.get('asks') else 0,
            }
        except Exception as e:
            logger.error(f"❌ خطأ في الحصول على بيانات السوق: {e}")
            return None
    
    def analyze_market(self, market_data: Dict) -> Optional[Dict]:
        """تحليل السوق باستخدام الذكاء الاصطناعي"""
        try:
            # تدريب النموذج
            if not self.analyzer.is_trained:
                logger.info("🧠 جاري تدريب نموذج الذكاء الاصطناعي...")
                self.analyzer.train_model(market_data['candlesticks'])
            
            # التنبؤ
            prediction = self.analyzer.predict_next_candle(market_data['candlesticks'])
            
            # حساب المؤشرات الفنية
            df = pd.DataFrame(market_data['candlesticks'], columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume'
            ])
            df['close'] = pd.to_numeric(df['close'])
            df['volume'] = pd.to_numeric(df['volume'])
            df['open'] = pd.to_numeric(df['open'])
            df['high'] = pd.to_numeric(df['high'])
            df['low'] = pd.to_numeric(df['low'])
            
            indicators = self.analyzer.calculate_technical_indicators(df)
            
            return {
                'prediction': prediction,
                'indicators': indicators,
                'timestamp': datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"❌ خطأ في تحليل السوق: {e}")
            return None
    
    def generate_trading_signal(self, analysis: Dict, 
                               market_data: Dict) -> Optional[Dict]:
        """توليد إشارة التداول"""
        try:
            current_price = market_data['current_price']
            
            # استراتيجية الزخم
            momentum_decision = self.strategy.momentum_strategy(
                analysis['prediction'],
                analysis['indicators'],
                current_price
            )
            
            # استراتيجية العودة للمتوسط
            mean_reversion_decision = self.strategy.mean_reversion_strategy(
                analysis['indicators'],
                current_price
            )
            
            # دمج الإشارات
            if momentum_decision.confidence > mean_reversion_decision.confidence:
                final_decision = momentum_decision
                strategy_used = "Momentum"
            elif mean_reversion_decision.confidence > momentum_decision.confidence:
                final_decision = mean_reversion_decision
                strategy_used = "Mean Reversion"
            else:
                final_decision = momentum_decision
                strategy_used = "Hybrid"
            
            # تطبيق فلاتر إدارة المخاطر
            open_positions = len(self.strategy.open_positions)
            can_execute = self.strategy.risk_management_filter(
                final_decision,
                open_positions,
                self.daily_trades,
                config.MAX_TRADES_PER_DAY,
                config.MAX_DAILY_LOSS
            )
            
            return {
                'decision': final_decision,
                'strategy': strategy_used,
                'can_execute': can_execute,
                'open_positions': open_positions
            }
        except Exception as e:
            logger.error(f"❌ خطأ في توليد الإشارة: {e}")
            return None
    
    def execute_trade(self, signal: Dict, market_data: Dict) -> bool:
        """تنفيذ صفقة التداول"""
        try:
            if not signal['can_execute']:
                logger.info("⏭️  تم تخطي الصفقة - فشلت فلاتر إدارة المخاطر")
                return False
            
            decision = signal['decision']
            
            if decision.signal == TradingSignal.HOLD:
                logger.info("⏸️  لا توجد إشارة واضحة - في وضع انتظار")
                return False
            
            symbol = config.TRADING_PAIR
            current_price = market_data['current_price']
            
            logger.info("=" * 80)
            logger.info(f"📊 إشارة {decision.signal.value.upper()} قوية!")
            logger.info(f"   الاستراتيجية: {signal['strategy']}")
            logger.info(f"   مستوى الثقة: {decision.confidence * 100:.1f}%")
            logger.info(f"   السعر الحالي: ${current_price:.2f}")
            logger.info(f"   نقطة الدخول: ${decision.entry_price:.2f}")
            logger.info(f"   وقف الخسارة: ${decision.stop_loss:.2f}")
            logger.info(f"   جني الأرباح: ${decision.take_profit:.2f}")
            logger.info(f"   حجم المركز: {decision.position_size:.4f} {symbol.split('/')[0]}")
            logger.info(f"   السبب: {decision.reason}")
            
            # تنفيذ الأمر
            if decision.signal == TradingSignal.BUY:
                order = self.api.create_order(
                    symbol=symbol,
                    side='buy',
                    quantity=decision.position_size,
                    price=current_price
                )
                logger.info(f"✅ تم تنفيذ أمر شراء: {order}")
            
            elif decision.signal == TradingSignal.SELL:
                order = self.api.create_order(
                    symbol=symbol,
                    side='sell',
                    quantity=decision.position_size,
                    price=current_price
                )
                logger.info(f"✅ تم تنفيذ أمر بيع: {order}")
            
            # حفظ المركز المفتوح
            self.strategy.open_positions.append({
                'signal': decision.signal.value,
                'entry_price': current_price,
                'stop_loss': decision.stop_loss,
                'take_profit': decision.take_profit,
                'position_size': decision.position_size,
                'timestamp': time.time()
            })
            
            self.daily_trades += 1
            self.last_trade_time = time.time()
            logger.info("=" * 80)
            
            return True
        
        except Exception as e:
            logger.error(f"❌ خطأ في تنفيذ الصفقة: {e}")
            return False
    
    def update_portfolio(self) -> Dict:
        """تحديث معلومات المحفظة"""
        try:
            balance = self.api.get_balance()
            trades = self.api.get_trade_history(limit=20)
            
            logger.info("📈 معلومات المحفظة:")
            logger.info(f"   {json.dumps(balance, indent=2)}")
            
            return balance
        except Exception as e:
            logger.error(f"❌ خطأ في تحديث المحفظة: {e}")
            return {}
    
    def print_status(self):
        """طباعة حالة البوت"""
        logger.info("=" * 80)
        logger.info("📊 حالة البوت الحالية:")
        logger.info(f"   حالة التشغيل: {'🟢 مشغل' if self.is_running else '🔴 متوقف'}")
        logger.info(f"   رأس المال: ${self.strategy.current_balance:.2f}")
        logger.info(f"   الربح/الخسارة: ${self.total_pnl:.2f}")
        logger.info(f"   الصفقات اليومية: {self.daily_trades}")
        logger.info(f"   المراكز المفتوحة: {len(self.strategy.open_positions)}")
        logger.info(f"   آخر صفقة: {self.last_trade_time or 'لا توجد'}")
        logger.info("=" * 80)
    
    def run(self):
        """حلقة البوت الرئيسية"""
        logger.info("\n🚀 بدء حلقة البوت الرئيسية...\n")
        self.is_running = True
        
        iteration = 0
        
        while self.is_running:
            try:
                iteration += 1
                logger.info(f"\n{'=' * 80}")
                logger.info(f"📍 التكرار #{iteration} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                logger.info(f"{'=' * 80}\n")
                
                # 1. الحصول على بيانات السوق
                logger.info("🔄 جاري جلب بيانات السوق...")
                market_data = self.get_market_data()
                
                if not market_data:
                    logger.warning("⚠️  لم يتم الحصول على بيانات السوق - إعادة المحاولة...")
                    time.sleep(config.UPDATE_INTERVAL)
                    continue
                
                logger.info(f"✅ السعر الحالي: ${market_data['current_price']:.2f}")
                
                # 2. تحليل السوق
                logger.info("🧠 جاري تحليل السوق...")
                analysis = self.analyze_market(market_data)
                
                if not analysis:
                    logger.warning("⚠️  فشل تحليل السوق")
                    time.sleep(config.UPDATE_INTERVAL)
                    continue
                
                logger.info(f"📈 التنبؤ: {analysis['prediction']['signal']} (ثقة: {analysis['prediction']['confidence']:.1%})")
                
                # 3. توليد إشارة التداول
                logger.info("📊 جاري توليد إشارة التداول...")
                signal = self.generate_trading_signal(analysis, market_data)
                
                if signal:
                    logger.info(f"🎯 الإشارة: {signal['decision'].signal.value} (الاستراتيجية: {signal['strategy']})")
                
                # 4. تنفيذ الصفقة
                self.execute_trade(signal, market_data)
                
                # 5. تحديث المحفظة
                self.update_portfolio()
                
                # 6. طباعة الحالة
                self.print_status()
                
                # الانتظار قبل التكرار التالي
                logger.info(f"⏳ الانتظار {config.UPDATE_INTERVAL} ثانية قبل التحديث التالي...")
                time.sleep(config.UPDATE_INTERVAL)
                
            except KeyboardInterrupt:
                logger.info("\n\n⚠️  تم إيقاف البوت من قبل المستخدم")
                self.is_running = False
                break
            except Exception as e:
                logger.error(f"❌ خطأ في الحلقة الرئيسية: {e}")
                time.sleep(config.UPDATE_INTERVAL)
                continue
        
        logger.info("\n\n" + "=" * 80)
        logger.info("🛑 تم إيقاف البوت")
        logger.info(f"📊 الإحصائيات النهائية:")
        logger.info(f"   إجمالي الصفقات: {self.daily_trades}")
        logger.info(f"   الربح/الخسارة: ${self.total_pnl:.2f}")
        logger.info(f"   المحفظة النهائية: ${self.strategy.current_balance:.2f}")
        logger.info("=" * 80 + "\n")

def main():
    """الدالة الرئيسية"""
    try:
        bot = TradingBot()
        bot.run()
    except Exception as e:
        logger.error(f"❌ خطأ فادح: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
