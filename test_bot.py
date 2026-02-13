#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
🧪 نص اختبار شامل لبوت التداول

يقوم باختبار:
✅ الاتصال بـ API
✅ جودة البيانات
✅ النماذج الذكية
✅ الاستراتيجيات
✅ إدارة المخاطر
"""

import sys
import time
from datetime import datetime

def test_imports():
    """اختبار استيراد المكتبات"""
    print("🔍 اختبار استيراد المكتبات...")
    try:
        import numpy as np
        import pandas as pd
        from sklearn.ensemble import RandomForestRegressor
        import requests
        print("✅ جميع المكتبات مثبتة بنجاح\n")
        return True
    except ImportError as e:
        print(f"❌ خطأ في استيراد: {e}")
        print("💡 اجعل: pip install -r requirements.txt")
        return False

def test_config():
    """اختبار الإعدادات"""
    print("⚙️ اختبار الإعدادات...")
    try:
        from config import config
        
        required_keys = ['API_KEY', 'API_SECRET']
        for key in required_keys:
            value = getattr(config, key, None)
            if not value or value == f'your_{key.lower()}_here':
                print(f"❌ {key} غير معين - عدّل ملف .env")
                return False
        
        print(f"✅ الإعدادات صحيحة")
        print(f"   رأس المال الأولي: ${config.INITIAL_CAPITAL}")
        print(f"   المخاطرة لكل صفقة: {config.RISK_PER_TRADE * 100}%")
        print(f"   فترة التحديث: {config.UPDATE_INTERVAL} ثانية\n")
        return True
    except Exception as e:
        print(f"❌ خطأ: {e}\n")
        return False

def test_api_connection():
    """اختبار الاتصال بـ API"""
    print("🔌 اختبار الاتصال بـ API...")
    try:
        from config import config
        from geta_api import GetaAPI
        
        api = GetaAPI(config.API_KEY, config.API_SECRET)
        
        # اختبار الاتصال
        account = api.get_account_info()
        
        if account:
            print("✅ تم الاتصال بـ API بنجاح")
            print(f"   الحساب: {account.get('email', 'N/A')}")
            print(f"   الحالة: {account.get('status', 'N/A')}\n")
            return True
        else:
            print("❌ لم تحصل على بيانات الحساب\n")
            return False
    except Exception as e:
        print(f"❌ خطأ في الاتصال: {e}")
        print("💡 تحقق من API_KEY و API_SECRET في ملف .env\n")
        return False

def test_market_data():
    """اختبار الحصول على بيانات السوق"""
    print("📊 اختبار جلب بيانات السوق...")
    try:
        from config import config
        from geta_api import GetaAPI
        
        api = GetaAPI(config.API_KEY, config.API_SECRET)
        
        # جلب السعر الحالي
        ticker = api.get_ticker(config.TRADING_PAIR)
        print(f"✅ تم جلب السعر الحالي")
        print(f"   {config.TRADING_PAIR}: ${ticker.get('last', 'N/A')}\n")
        
        # جلب بيانات الشموع
        candlesticks = api.get_candlestick(config.TRADING_PAIR, '1h', 10)
        print(f"✅ تم جلب {len(candlesticks)} شمعة")
        print(f"   آخر 3 أسعار: {[float(c[4]) for c in candlesticks[-3:]]}\n")
        
        return True, candlesticks
    except Exception as e:
        print(f"❌ خطأ: {e}\n")
        return False, []

def test_market_analyzer(candlesticks):
    """اختبار محلل السوق"""
    print("🧠 اختبار محلل السوق...")
    try:
        from market_analyzer import MarketAnalyzer
        import pandas as pd
        
        analyzer = MarketAnalyzer()
        
        # تدريب النموذج
        print("   جاري تدريب النموذج...")
        success = analyzer.train_model(candlesticks)
        
        if success:
            print("✅ تم تدريب النموذج بنجاح")
            
            # التنبؤ
            prediction = analyzer.predict_next_candle(candlesticks)
            print(f"   التنبؤ: {prediction['signal']}")
            print(f"   مستوى الثقة: {prediction['confidence']:.1%}")
            print(f"   السعر المتنبأ به: ${prediction['predicted_price']:.2f}\n")
            return True, analyzer, prediction
        else:
            print("❌ فشل التدريب\n")
            return False, None, None
    except Exception as e:
        print(f"❌ خطأ: {e}\n")
        return False, None, None

def test_trading_strategy(analyzer_data, market_price):
    """اختبار استراتيجيات التداول"""
    print("📈 اختبار استراتيجيات التداول...")
    try:
        from trading_strategy import TradingStrategy
        from config import config
        
        strategy = TradingStrategy(config.INITIAL_CAPITAL)
        analyzer, prediction = analyzer_data
        
        # استراتيجية الزخم
        decision = strategy.momentum_strategy(prediction, {
            'rsi': 35,
            'macd': 100,
            'bb_upper': market_price * 1.05,
            'bb_lower': market_price * 0.95,
            'sma_14': market_price,
            'atr': market_price * 0.02
        }, market_price)
        
        print(f"✅ استراتيجية الزخم")
        print(f"   الإشارة: {decision.signal.value}")
        print(f"   مستوى الثقة: {decision.confidence:.1%}")
        print(f"   وقف الخسارة: ${decision.stop_loss:.2f}")
        print(f"   جني الأرباح: ${decision.take_profit:.2f}\n")
        
        return True
    except Exception as e:
        print(f"❌ خطأ: {e}\n")
        return False

def test_portfolio_management():
    """اختبار إدارة المحفظة"""
    print("💰 اختبار إدارة المحفظة...")
    try:
        from config import config
        
        initial_capital = config.INITIAL_CAPITAL
        risk_per_trade = config.RISK_PER_TRADE
        
        # محاكاة حساب حجم المركز
        current_price = 45000
        stop_loss = 44000
        
        risk_amount = initial_capital * risk_per_trade
        price_difference = abs(current_price - stop_loss)
        position_size = risk_amount / price_difference
        
        print(f"✅ حساب حجم المركز")
        print(f"   رأس المال: ${initial_capital}")
        print(f"   المخاطرة لكل صفقة: {risk_per_trade * 100}%")
        print(f"   مبلغ المخاطرة: ${risk_amount:.2f}")
        print(f"   حجم المركز: {position_size:.4f} BTC\n")
        
        return True
    except Exception as e:
        print(f"❌ خطأ: {e}\n")
        return False

def run_all_tests():
    """تشغيل جميع الاختبارات"""
    print("\n" + "=" * 80)
    print("🧪 اختبار شامل لبوت التداول الذكي")
    print("=" * 80 + "\n")
    
    tests = []
    
    # 1. اختبار الاستيراد
    tests.append(("استيراد المكتبات", test_imports()))
    if not tests[-1][1]:
        print("\n❌ فشل الاختبار - توقف")
        return False
    
    # 2. اختبار الإعدادات
    tests.append(("الإعدادات", test_config()))
    if not tests[-1][1]:
        print("\n❌ فشل الاختبار - توقف")
        return False
    
    # 3. اختبار API
    tests.append(("الاتصال بـ API", test_api_connection()))
    if not tests[-1][1]:
        print("\n❌ فشل الاختبار - توقف")
        return False
    
    # 4. اختبار بيانات السوق
    market_data_ok, candlesticks = test_market_data()
    tests.append(("بيانات السوق", market_data_ok))
    if not market_data_ok:
        print("\n❌ فشل الاختبار - توقف")
        return False
    
    # 5. اختبار محلل السوق
    analyzer_ok, analyzer, prediction = test_market_analyzer(candlesticks)
    tests.append(("محلل السوق", analyzer_ok))
    if not analyzer_ok:
        print("\n❌ فشل الاختبار - توقف")
        return False
    
    # 6. اختبار استراتيجيات التداول
    current_price = float(candlesticks[-1][4])
    tests.append(("استراتيجيات التداول", test_trading_strategy((analyzer, prediction), current_price)))
    
    # 7. اختبار إدارة المحفظة
    tests.append(("إدارة المحفظة", test_portfolio_management()))
    
    # الملخص
    print("=" * 80)
    print("📊 ملخص الاختبارات:")
    print("=" * 80)
    
    passed = sum(1 for _, result in tests if result)
    total = len(tests)
    
    for test_name, result in tests:
        status = "✅" if result else "❌"
        print(f"{status} {test_name}")
    
    print("=" * 80)
    print(f"النتيجة: {passed}/{total} اختبار نجح")
    print("=" * 80 + "\n")
    
    if passed == total:
        print("✅ جميع الاختبارات نجحت!")
        print("🚀 يمكنك تشغيل البوت الآن: python trading_bot.py\n")
        return True
    else:
        print(f"❌ {total - passed} اختبار فشل - صحح المشاكل أولاً\n")
        return False

if __name__ == "__main__":
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ خطأ فادح: {e}\n")
        sys.exit(1)
