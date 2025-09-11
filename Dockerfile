FROM rust:slim-buster AS rust_builder
WORKDIR /app
COPY . .

FROM python:3.10-slim

WORKDIR /app

# Установка зависимостей
RUN apt-get update && \
    apt-get install -y build-essential gcc libpq-dev ffmpeg && \
    apt-get clean

RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
ENV PATH="/root/.cargo/bin:${PATH}"

# Копирование зависимостей
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir shazamio

# Копирование приложения
COPY . .

# Запуск приложения
CMD ["python", "main.py"]