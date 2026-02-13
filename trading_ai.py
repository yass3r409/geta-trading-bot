import ccxt
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
import time

# إعداد المنصة (Binance كمثال)
exchange = ccxt.binance()
symbol = 'BTC/USDT'
timeframe = '1h'

def calculate_rsi(series, period=14):
    delta = series.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

def prepare_data():
    bars = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=500)
    df = pd.DataFrame(bars, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
    df['rsi'] = calculate_rsi(df['close'])
    df['target'] = np.where(df['close'].shift(-1) > df['close'], 1, 0)
    return df.dropna()

def start_bot():
    print(f"جاري تدريب الذكاء الاصطناعي على {symbol}...")
    df = prepare_data()
    X = df[['open', 'high', 'low', 'close', 'volume', 'rsi']]
    y = df['target']
    
    model = RandomForestClassifier(n_estimators=100)
    model.fit(X, y)
    print("✓ البوت جاهز ويعمل الآن.")

    while True:
        try:
            current_data = prepare_data().iloc[-1:]
            features = current_data[['open', 'high', 'low', 'close', 'volume', 'rsi']]
            prediction = model.predict(features)[0]
            prob = model.predict_proba(features)[0]
            
            signal = "BUY 🚀" if prediction == 1 else "SELL 🔻"
            print(f"السعر الحالي: {current_data['close'].values[0]} | الإشارة: {signal} | الثقة: {max(prob)*100:.2f}%")
            time.sleep(300) # فحص كل 5 دقائق
        except Exception as e:
            print(f"خطأ: {e}")
            time.sleep(10)

if __name__ == "__main__":
