FROM python:3.10-slim

# تعيين مجلد العمل
WORKDIR /app

# تثبيت المكتبات النظامية المطلوبة
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# نسخ ملفات المتطلبات
COPY requirements.txt .

# تثبيت المكتبات Python
RUN pip install --no-cache-dir -r requirements.txt

# نسخ كود البوت
COPY . .

# إنشاء مجلد السجلات
RUN mkdir -p logs

# جعل ملف البوت قابلاً للتنفيذ
RUN chmod +x trading_bot.py

# متغيرات البيئة
ENV PYTHONUNBUFFERED=1
ENV LOG_LEVEL=INFO

# تشغيل البوت
CMD ["python", "trading_bot.py"]
