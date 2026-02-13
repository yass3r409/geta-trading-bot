import requests
import hashlib
import hmac
import time
import json
from typing import Dict, List, Optional
import logging
from config import config

logging.basicConfig(level=config.LOG_LEVEL)
logger = logging.getLogger(__name__)

class GetaAPI:
    """فئة الاتصال الآمن بـ API منصة Geta"""
    
    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = config.GETA_API_URL
        self.session = requests.Session()
        
    def _sign_request(self, method: str, endpoint: str, params: Dict = None) -> Dict:
        """توقيع الطلب بشكل آمن"""
        timestamp = str(int(time.time() * 1000))
        
        if params is None:
            params = {}
        
        params['timestamp'] = timestamp
        params['apikey'] = self.api_key
        
        # ترتيب المعاملات
        param_str = '&'.join([f"{k}={v}" for k, v in sorted(params.items())])
        
        # إنشاء التوقيع
        signature = hmac.new(
            self.api_secret.encode(),
            param_str.encode(),
            hashlib.sha256
        ).hexdigest()
        
        params['sign'] = signature
        return params
    
    def _request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """إجراء طلب HTTP آمن"""
        url = f"{self.base_url}{endpoint}"
        
        params = kwargs.get('params', {})
        signed_params = self._sign_request(method, endpoint, params)
        
        try:
            for attempt in range(config.MAX_RETRIES):
                try:
                    if method.upper() == 'GET':
                        response = self.session.get(url, params=signed_params, timeout=10)
                    else:
                        response = self.session.post(url, json=signed_params, timeout=10)
                    
                    response.raise_for_status()
                    return response.json()
                except requests.exceptions.Timeout:
                    if attempt < config.MAX_RETRIES - 1:
                        time.sleep(config.RETRY_DELAY)
                    else:
                        raise
        except Exception as e:
            logger.error(f"❌ خطأ في الطلب: {e}")
            raise
    
    def get_account_info(self) -> Dict:
        """الحصول على معلومات الحساب والرصيد"""
        return self._request('GET', '/account')
    
    def get_balance(self) -> Dict:
        """الحصول على رصيد المحفظة"""
        return self._request('GET', '/balance')
    
    def get_ticker(self, symbol: str) -> Dict:
        """الحصول على سعر العملة الحالي"""
        return self._request('GET', '/ticker', params={'symbol': symbol})
    
    def get_candlestick(self, symbol: str, interval: str, limit: int = 100) -> List[List]:
        """الحصول على بيانات الشموع (Candlestick)"""
        return self._request('GET', '/candlestick', params={
            'symbol': symbol,
            'interval': interval,
            'limit': limit
        })
    
    def get_order_book(self, symbol: str, limit: int = 20) -> Dict:
        """الحصول على عمق السوق (Order Book)"""
        return self._request('GET', '/depth', params={
            'symbol': symbol,
            'limit': limit
        })
    
    def create_order(self, symbol: str, side: str, quantity: float, price: float = None) -> Dict:
        """إنشاء أمر تداول جديد
        
        Args:
            symbol: زوج التداول (BTC/USDT)
            side: نوع الأمر (buy/sell)
            quantity: الكمية
            price: السعر (اختياري للأوامر السوقية)
        """
        params = {
            'symbol': symbol,
            'side': side,
            'quantity': quantity
        }
        
        if price:
            params['price'] = price
            params['type'] = 'limit'
        else:
            params['type'] = 'market'
        
        logger.info(f"📝 إنشاء أمر: {side} {quantity} {symbol} بسعر {price or 'سوق'}")
        return self._request('POST', '/order', params=params)
    
    def cancel_order(self, order_id: str) -> Dict:
        """إلغاء أمر"""
        return self._request('POST', '/order/cancel', params={'orderId': order_id})
    
    def get_order_status(self, order_id: str) -> Dict:
        """الحصول على حالة الأمر"""
        return self._request('GET', '/order', params={'orderId': order_id})
    
    def get_open_orders(self, symbol: str = None) -> List[Dict]:
        """الحصول على الأوامر المفتوحة"""
        params = {}
        if symbol:
            params['symbol'] = symbol
        return self._request('GET', '/openOrders', params=params)
    
    def get_trade_history(self, symbol: str = None, limit: int = 100) -> List[Dict]:
        """الحصول على سجل الصفقات"""
        params = {'limit': limit}
        if symbol:
            params['symbol'] = symbol
        return self._request('GET', '/trades', params=params)

# مثال على الاستخدام
if __name__ == "__main__":
    api = GetaAPI(config.API_KEY, config.API_SECRET)
    
    # اختبار الاتصال
    print("🔄 اختبار الاتصال بـ API...")
    try:
        account = api.get_account_info()
        print(f"✅ تم الاتصال بنجاح: {account}")
    except Exception as e:
        print(f"❌ فشل الاتصال: {e}")
