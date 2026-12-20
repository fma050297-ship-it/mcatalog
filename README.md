# Movie Catalog API

## 1. Название и назначение сервиса

Movie Catalog API - это headless-приложение (REST API) для хранения и управления каталогом фильмов. Работа идет через HTTP-запросы в формате JSON.

Что умеет сервис:
- добавлять новые фильмы
- выдавать список фильмов с фильтром по жанру и пагинацией (limit и offset)
- искать конкретный фильм по id
- обновлять данные фильма
- удалять фильмы из базы

## 2. Архитектура и зависимости

Используемый стек:
- Python 3.14 и FastAPI (запуск через Uvicorn)
- SQLAlchemy для работы с базой данных
- Pytest и HTTPX для юнит-тестов
- Flake8, Black и pre-commit для проверки стиля кода и запуска тестов перед коммитом
- Docker и Docker Compose

Взаимодействие с другими сервисами: с внешними API напрямую не общается, принимает запросы от клиентов и возвращает JSON.

Используемые внешние сервисы (БД):
- PostgreSQL 15 - используется при запуске через Docker Compose
- SQLite - используется по умолчанию при обычном локальном запуске без Docker

Основные файлы проекта:
- `main.py` - эндпоинты REST API и схемы данных
- `database.py` - настройка подключения к БД и модель таблицы фильмов
- `test_main.py` - юнит-тесты
- `Dockerfile` и `docker-compose.yml` - сборка приложения и базы PostgreSQL в контейнерах
- `.pre-commit-config.yaml` - настройка Git-хуков (black, flake8, pytest)

## 3. Способы запуска сервиса

### Запуск через Docker

Нужен установленный и запущенный Docker Desktop.

```bash
git clone https://github.com/fma050297-ship-it/mcatalog.git
cd mcatalog
docker compose up --build
```

После запуска сервис доступен по адресу `http://127.0.0.1:8000`.
Остановить контейнеры:

```bash
docker compose down
```

### Локальный запуск без Docker

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

### Переменные окружения (.env)

Пример переменных находится в файле `.env.example`. При запуске через Docker можно создать свой `.env` на его основе (если файла нет, подставятся значения по умолчанию из `docker-compose.yml`):

- `POSTGRES_USER` - имя пользователя PostgreSQL (по умолчанию `postgres`)
- `POSTGRES_PASSWORD` - пароль PostgreSQL (по умолчанию `postgres`)
- `POSTGRES_DB` - название базы данных (по умолчанию `mcatalog`)
- `DATABASE_URL` - строка подключения к базе (`postgresql+psycopg2://postgres:postgres@db:5432/mcatalog`). Если не задана, создается локальный файл `movies.db` (SQLite).

## 4. API документация

После запуска приложения Swagger-документация (OpenAPI) открывается по ссылке:
`http://127.0.0.1:8000/docs`

Список эндпоинтов:
- `GET /` - проверка работы сервиса
- `POST /movies` - добавление фильма (код 201)
- `GET /movies` - список фильмов, можно передавать параметры `genre`, `limit`, `offset`
- `GET /movies/{movie_id}` - получить фильм по id (если не найден - 404)
- `PUT /movies/{movie_id}` - обновить все поля фильма по id (если не найден - 404)
- `DELETE /movies/{movie_id}` - удалить фильм по id (код 204, если не найден - 404)

Пример JSON для создания или обновления фильма (`POST` / `PUT`):

```json
{
  "title": "Интерстеллар",
  "director": "Кристофер Нолан",
  "release_year": 2014,
  "genre": "Фантастика",
  "rating": 8.6
}
```

## 5. Как тестировать

Для запуска юнит-тестов (используется временная база SQLite в памяти, основная база не затрагивается):

```bash
python -m pytest -v
```

Для автоматического запуска линтеров и тестов перед каждым коммитом (Git hooks):

```bash
pre-commit install
```

Запустить все проверки (`black`, `flake8`, `pytest`) вручную:

```bash
pre-commit run --all-files
```

## 6. Контакты и поддержка

Автор: Федоров Максим.

Связаться или сообщить об ошибке можно через GitHub Issues:
https://github.com/fma050297-ship-it/mcatalog/issues