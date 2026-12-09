# Async SWAPI Parser

Практическое задание «Event loop. Asyncio».
Асинхронный пайплайн для загрузки данных о персонажах Star Wars (API SWAPI) и сохранения их в PostgreSQL.

## Инструменты
- Python 3.10+
- aiohttp, asyncpg, SQLAlchemy
- Docker / Docker Compose

## Инструкция по запуску
1. Поднять базу данных в фоновом режиме:
   `docker compose up -d`
2. Создать виртуальное окружение и установить зависимости:
   `pip install -r requirements.txt`
3. Создать таблицу в базе данных (миграция):
   `python models.py`
4. Запустить асинхронный скрипт загрузки данных:
   `python load_data.py`
