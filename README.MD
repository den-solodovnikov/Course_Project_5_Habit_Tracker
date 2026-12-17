Курсовая работа.
Проект 8. Трекер привычек
Описание:
Проект "Трекер привычек" - это на проект на Django, 
которое позволяет пользователям собирать базу привычек,
способствует приобретению новых полезных привычек и искоренению старых плохих привычек.

Установка:
Установите на свой компьютер GitHub.
Клонируйте репозиторий с GitHub с помощью веб-URL.
 git clone git@github.com:den-solodovnikov/Course_Project_5_Habit_Tracker.git

Использование:
# Habit Tracker API

Бэкенд-приложение на Django REST Framework для трекинга привычек с напоминаниями через Telegram. 
Проект контейнеризирован (Docker Compose) и настроен для автоматического тестирования и деплоя (GitHub Actions).

## Стек и сервисы

* **Backend:** Python 3.14, Django, DRF, SimpleJWT, Gunicorn
* **База данных и брокер:** PostgreSQL 16, Redis 7
* **Фоновые задачи:** Celery, Celery Beat
* **Веб-сервер:** Nginx (порт `80`, проксирование на Django и раздача статики/медиа)
* **CI/CD:** GitHub Actions, Docker Hub

---

## Локальный запуск

1. **Клонируйте репозиторий и создайте файл `.env` из шаблона:**
   ```bash
   git clone <URL_ВАШЕГО_РЕПОЗИТОРИЯ>
   cd <ПАПКА_ПРОЕКТА>
   cp .env.example .env
   ```
   *(Заполните `.env` своими значениями: `SECRET_KEY`, параметры `POSTGRES_*`, 
   `CELERY_BROKER_URL=redis://redis:6379/0`, `TELEGRAM_BOT_TOKEN`, `DOCKER_HUB_USERNAME`).*

2. **Запустите все сервисы одной командой:**
   ```bash
   docker compose up -d --build
   ```

3. **Создайте суперпользователя (при необходимости):**
   ```bash
   docker compose exec web python manage.py createsuperuser
   ```

После запуска проект доступен по адресам:
* **Swagger:** `http://localhost/swagger/`
* **Админка:** `http://localhost/admin/`

Остановка контейнеров: `docker compose down`

---

## Настройка CI/CD и деплоя на сервер

Пайплайн (`.github/workflows/ci_cd.yml`) срабатывает при `push` и `pull_request` в ветку `develop`: проверяет код (`flake8`), запускает тесты Django с PostgreSQL и Redis, собирает образы в Docker Hub и разворачивает проект на сервере.

### 1. Подготовка сервера (Ubuntu/Debian)
1. Установите Docker и Docker Compose:
   ```bash
   sudo apt update && sudo apt install -y docker.io docker-compose-v2
   ```
2. Создайте папку `~/app` и заполните рабочий файл `.env` (`DEBUG=False`, реальные токены и `CSRF_TRUSTED_ORIGINS_1=http://<SERVER_IP>`):
   ```bash
   mkdir -p ~/app && nano ~/app/.env
   ```
3. Добавьте публичный SSH-ключ в `~/.ssh/authorized_keys` для доступа GitHub Actions.

### 2. Секреты репозитория GitHub
Добавьте в **Settings -> Secrets and variables -> Actions**:
* `DOCKER_HUB_USERNAME` — логин Docker Hub
* `DOCKER_HUB_ACCESS_TOKEN` — токен доступа Docker Hub
* `SERVER_IP` — IP-адрес сервера
* `SSH_USER` — пользователь сервера для SSH
* `SSH_KEY` — приватный SSH-ключ
* `SECRET_KEY`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` — переменные для прогона тестов в CI

После мержа изменений в ветку `develop` приложение автоматически обновится на сервере по адресу `http://81.26.182.116/`.

Автор проекта:
Denis Solodovnikov