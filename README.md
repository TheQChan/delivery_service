# Служба международной доставки

Микросервис для расчета стоимости доставки посылок, реализованный на FastAPI с PostgreSQL в луковой архитектуре.

## Функциональность

### API Эндпоинты

1. **POST /api/v1/packages/** - Регистрация новой посылки
2. **GET /api/v1/package-types/** - Получение всех типов посылок
3. **GET /api/v1/packages/** - Получение списка посылок с пагинацией и фильтрацией
4. **GET /api/v1/packages/{package_id}** - Получение данных о посылке по ID
5. **POST /api/v1/tasks/calculate-delivery-costs/** - Запуск расчета стоимости (для отладки)
6. **POST /api/v1/tasks/refresh-currency/** - Обновление курса валюты (для отладки)

### Периодические задачи

- Расчет стоимости доставки каждые 5 минут для необработанных посылок
- Кэширование курса доллара в Redis

## Архитектура

Проект реализован в луковой архитектуре:

```
app/
├── core/           # Ядро приложения (конфигурация, БД, Redis, Celery)
├── domain/         # Доменная модель (модели, схемы)
├── repository/     # Слой доступа к данным
├── services/       # Бизнес-логика
├── api/           # API роуты
├── tasks/         # Celery задачи
└── scripts/       # Скрипты инициализации
```

## Технологии

- **FastAPI** - веб-фреймворк
- **PostgreSQL** - база данных
- **Redis** - кэширование
- **Celery** - асинхронные задачи
- **SQLAlchemy** - ORM
- **Pydantic** - валидация данных
- **Docker** - контейнеризация

## Запуск

Создать .env файл с переменными из config.py

### С помощью Docker Compose

```bash
# Клонирование репозитория
git clone <repository-url>
cd delivery_service

# Запуск всех сервисов
docker-compose up -d

# Инициализация базы данных
docker-compose exec app python -m app.scripts.init_db
```

### Локальный запуск

```bash
# Установка зависимостей
pip install -r requirements.txt

# Настройка переменных окружения
cp .env.example .env
# Отредактируйте .env файл

# Запуск миграций
alembic upgrade head

# Инициализация типов посылок
python -m app.scripts.init_db

# Запуск приложения
uvicorn app.main:app --reload

# Запуск Celery worker (в отдельном терминале)
celery -A app.core.celery_app worker --loglevel=info

# Запуск Celery beat (в отдельном терминале)
celery -A app.core.celery_app beat --loglevel=info
```

## API Документация

После запуска приложения документация доступна по адресам:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Формула расчета стоимости доставки

```
Стоимость = (вес в кг * 0.5 + стоимость содержимого в USD * 0.01) * курс USD к RUB
```

## Типы посылок

1. **Одежда** - одежда и текстильные изделия
2. **Электроника** - электронные устройства и гаджеты
3. **Разное** - прочие товары

## Особенности

- Отслеживание пользователей по сессиям (без авторизации)
- Валидация входных данных через Pydantic
- Кэширование курса валюты в Redis
- Периодические задачи через Celery
- Пагинация и фильтрация списка посылок
- Стандартизированные ответы и обработка ошибок
- Логирование всех операций

## Тестирование

```bash
# Запуск тестов
pytest

# Запуск с покрытием
pytest --cov=app
```

## Разработка

### Структура проекта

```
delivery_service/
├── app/                    # Основной код приложения
│   ├── api/               # API роуты
│   ├── core/              # Конфигурация и ядро
│   ├── domain/            # Модели и схемы
│   ├── repository/        # Репозитории
│   ├── services/          # Бизнес-логика
│   ├── tasks/             # Celery задачи
│   └── scripts/           # Скрипты
├── alembic/               # Миграции базы данных
├── tests/                 # Тесты
├── docker-compose.yml     # Docker Compose конфигурация
├── Dockerfile             # Docker образ
├── requirements.txt       # Зависимости Python
└── README.md             # Документация
```

### Добавление новых функций

1. Создайте модель в `app/domain/models.py`
2. Добавьте схему в `app/domain/schemas.py`
3. Создайте репозиторий в `app/repository/`
4. Реализуйте сервис в `app/services/`
5. Добавьте API роут в `app/api/routes.py`
6. Напишите тесты в `tests/`

## Мониторинг

- Логи приложения: `docker-compose logs app`
- Логи Celery: `docker-compose logs celery`
- Логи базы данных: `docker-compose logs db`
- Логи Redis: `docker-compose logs redis` 