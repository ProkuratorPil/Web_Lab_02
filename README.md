# Лабораторная работа №2: RESTful API с PostgreSQL

## Технологический стек
- Python 3.12 + FastAPI
- PostgreSQL 16
- SQLAlchemy (async) + Alembic
- Docker + Docker Compose

## Быстрый старт

```bash
# Запуск через Docker Compose
docker-compose up --build
```

После запуска API будет доступно по адресу: http://localhost:4200

## API Endpoints

| Метод | URI | Описание | Статус успеха |
|-------|-----|----------|---------------|
| GET | /users | Список пользователей (пагинация) | 200 OK |
| GET | /users/{id} | Получение пользователя по ID | 200 OK |
| POST | /users | Создание пользователя | 201 Created |
| PUT | /users/{id} | Полное обновление | 200 OK |
| PATCH | /users/{id} | Частичное обновление | 200 OK |
| DELETE | /users/{id} | Мягкое удаление (Soft Delete) | 204 No Content |

### Пагинация
- `GET /users?page=1&limit=10`
- Параметры: `page` (>= 1, по умолчанию 1), `limit` (1-100, по умолчанию 10)
- Ответ содержит `data` и `meta` (total, page, limit, totalPages)

## Команды для разработки

```bash
# Установка зависимостей
pip install -r requirements.txt

# Инициализация миграций
alembic upgrade head

# Запуск без Docker
uvicorn app.main:app --host 0.0.0.0 --port 4200
```

## Переменные окружения (.env)

| Переменная | Значение по умолчанию |
|-----------|----------------------|
| DB_USER | student |
| DB_PASSWORD | student_secure_password |
| DB_NAME | wp_labs |
| DB_HOST | localhost |
| DB_PORT | 5432 |
| PORT | 4200 |