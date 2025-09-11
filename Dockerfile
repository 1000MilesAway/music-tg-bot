FROM python:3.9-slim

WORKDIR /app

# Установка зависимостей
RUN apt-get update && \
    apt-get install -y gcc libpq-dev && \
    apt-get clean

# Копирование зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# RUN pip install --no-cache-dir shazamio

# Копирование приложения
COPY . .

# Запуск приложения
CMD ["python", "main.py"]