FROM python:3.12-slim

WORKDIR /app

# У контейнері слухаємо зовнішній інтерфейс, а параметри запуску читаємо з оточення.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Зміни в обробниках заявок не скидають кеш установлених пакетів.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/

# Сервіс тримає заявки в пам’яті, тому користувачу достатньо читати код.
RUN useradd --create-home --uid 1000 app
USER app

# Порт за замовчуванням і та сама точка входу, що в make run.
EXPOSE 8000
CMD ["python", "-m", "app"]
