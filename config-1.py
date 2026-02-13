import os
from dotenv import load_dotenv
import yaml

load_dotenv()

class Config:
    """إعدادات البوت الشاملة"""
    
    # API و الأمان
    API_KEY = os.getenv('GETA_API_KEY')
    API_SECRET = os.getenv('GETA_API_SECRET')
    GETA_API_URL = os.getenv('GETA_API_URL', 'https://api.geta.exchange')
    
    # إعدادات التداول
    TRADING_PAIR = 'BTC/USDT'
    INITIAL_CAPITAL = float(os.getenv('INITIAL_CAPITAL', 10000))
    MAX_POSITION_SIZE = float(os.getenv('MAX_POSITION_SIZE', 0.1))
    STOP_LOSS_PERCENT = float(os.getenv('STOP_LOSS_PERCENT', 2))
    TAKE_PROFIT_PERCENT = float(os.getenv('TAKE_PROFIT_PERCENT', 5))
    
    # إعدادات الذكاء الاصطناعي
    ML_MODEL = os.getenv('ML_MODEL', 'lstm')
    PREDICTION_CONFIDENCE = float(os.getenv('PREDICTION_CONFIDENCE', 0.65))
    USE_ENSEMBLE = os.getenv('USE_ENSEMBLE', 'True') == 'True'
    
    # المراقبة والتحديث
    UPDATE_INTERVAL = int(os.getenv('UPDATE_INTERVAL', 60))  # بالثواني
    CANDLE_INTERVAL = os.getenv('CANDLE_INTERVAL', '1h')  # 1h, 4h, 1d
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))
    RETRY_DELAY = int(os.getenv('RETRY_DELAY', 5))
    
    # قاعدة البيانات والتسجيل
    MONGODB_URI = os.getenv('MONGODB_URI', 'mongodb://localhost:27017')
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # إعدادات الإشعارات
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID')
    ENABLE_ALERTS = os.getenv('ENABLE_ALERTS', 'True') == 'True'
    
    # إدارة المخاطر
    RISK_PER_TRADE = float(os.getenv('RISK_PER_TRADE', 0.02))  # 2% من رأس المال
    MAX_TRADES_PER_DAY = int(os.getenv('MAX_TRADES_PER_DAY', 10))
    MAX_DAILY_LOSS = float(os.getenv('MAX_DAILY_LOSS', 0.05))  # 5% من رأس المال
    
    @classmethod
    def validate(cls):
        """التحقق من صحة الإعدادات"""
        required = ['API_KEY', 'API_SECRET']
        for key in required:
            if not getattr(cls, key):
                raise ValueError(f"❌ خطأ: {key} مفقود - أضفه في ملف .env")
        print("✅ تم التحقق من الإعدادات بنجاح")

config = Config()
