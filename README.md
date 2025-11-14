# Mock Globas Service (for tests)

Простой сервис, имитирующий ответы системы «Глобас»: поиск по ИНН/ИИН/названию,
возврат синтетической оценки и ответы по чек‑листу.

## Как запустить

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py  # или uvicorn main:app --reload
```

Откройте в браузере: http://localhost:8002

## Эндпоинты

- `GET /` — простая веб‑форма для поиска.
- `GET /api/search?inn=...&iin=...&name=...&limit=10` — поиск по ИНН/ИИН/названию.
- `GET /api/company/{id}` — карточка компании.
- `GET /api/checklist/{id}` — ответы по чек‑листу (JSON).

## Датасет

Синтетический, хранится в `data.json`. Можно дополнять/заменять своими данными.
Оценка (`globas_score`) рассчитывается по простым штрафам за риск‑факторы.

## Замечание

Сервис исключительно тестовый, не использует реальные данные и не является средством проверки контрагентов.

## Запуск в Docker / Docker Compose

### Вариант 1: Docker (один контейнер)
```bash
docker build -t mock-globas:latest .
docker run --rm -p 8000:8000 mock-globas:latest
# Откройте http://localhost:8002
```

### Вариант 2: Docker Compose
```bash
docker compose up --build -d
# Откройте http://localhost:8002
# Остановить: docker compose down
```

> Для разработки с live-reload раскомментируйте секцию `volumes` и команду `--reload` в `docker-compose.yml`.
