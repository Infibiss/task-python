# Device Analytics Service

REST-сервис на FastAPI для сбора показаний условных устройств и асинхронного расчета статистики через Celery.

## Возможности

- Создание пользователей устройств.
- Создание устройств с привязкой к пользователю.
- Прием показаний устройства в формате `{"x": float, "y": float, "z": float}`.
- Асинхронный анализ за весь период или по `date_from`/`date_to`.
- Статистика считается отдельно для осей `x`, `y`, `z`: `min`, `max`, `count`, `sum`, `median`.
- Анализ доступен по устройству и по пользователю: агрегировано по всем устройствам и отдельно по каждому устройству.

## Запуск через Docker Compose

```bash
docker compose up --build
```

API будет доступен на `http://localhost:8000`. При старте контейнер `api` применяет миграции Alembic.

Основные сервисы:

- `api`: FastAPI + Uvicorn.
- `worker`: Celery worker.
- `postgres`: PostgreSQL 16.
- `redis`: broker и result backend для Celery.

## Локальный запуск для разработки

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
DATABASE_URL=sqlite+pysqlite:///./dev.db .venv/bin/alembic upgrade head
DATABASE_URL=sqlite+pysqlite:///./dev.db \
CELERY_BROKER_URL=memory:// \
CELERY_RESULT_BACKEND=cache+memory:// \
CELERY_TASK_ALWAYS_EAGER=true \
CELERY_TASK_STORE_EAGER_RESULT=true \
.venv/bin/uvicorn app.main:app --reload
```

## API-примеры

```bash
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice"}'

curl -X POST http://localhost:8000/devices \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "name": "accelerometer-1"}'

curl -X POST http://localhost:8000/devices/1/measurements \
  -H "Content-Type: application/json" \
  -d '{"x": 1.2, "y": 3.4, "z": 5.6}'

curl -X POST "http://localhost:8000/analysis/devices/1"

curl http://localhost:8000/analysis/tasks/<task_id>
```

## Тесты

```bash
.venv/bin/pytest -q
```

## Нагрузочное тестирование

Сценарий находится в `locustfile.py`: каждый виртуальный пользователь создает пользователя и устройство, затем отправляет измерения и периодически запускает анализ.

Запуск:

```bash
.venv/bin/locust -f locustfile.py --headless -u 20 -r 5 -t 30s --host http://localhost:8000
```

Локальный прогон от 2026-05-15:

- Окружение: FastAPI на `127.0.0.1:8000`, SQLite `dev.db`, Celery в eager-режиме.
- Параметры: `20` пользователей, ramp-up `5` пользователей/сек, длительность `30s`.
- Итог: `2136` запросов, `0` ошибок, `71.63` req/s, средняя задержка `4 ms`, максимальная задержка `48 ms`.

| Метод | Endpoint | Запросы | Ошибки | Avg, ms | Max, ms | Req/s |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| POST | `/analysis/devices/{device_id}` | 165 | 0 | 4 | 22 | 5.53 |
| GET | `/analysis/tasks/{task_id}` | 270 | 0 | 1 | 12 | 9.05 |
| POST | `/analysis/users/{user_id}` | 173 | 0 | 5 | 31 | 5.80 |
| POST | `/devices` | 20 | 0 | 7 | 16 | 0.67 |
| POST | `/devices/{device_id}/measurements` | 1488 | 0 | 4 | 30 | 49.90 |
| POST | `/users` | 20 | 0 | 23 | 48 | 0.67 |
