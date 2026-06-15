# Онлайн-кинотеатр

## 1. Общая информация

Веб-приложение **nemesidaa** — онлайн-кинотеатр с доставкой закусок. Три сервиса:

| Сервис | Технологии | Назначение |
|--------|------------|------------|
| `db/` | PostgreSQL 16 | Фильмы, отзывы, пользователи, заказы |
| `go/` | Go, Gin, GORM | REST API |
| `nginx/` | Vue 3, Vite, Nginx | Фронтенд |

### Учётные записи (логин / пароль)

| Email | Пароль | Роль | Назначение |
|-------|--------|------|------------|
| `admin@cinema.ru` | `admin123` | admin | Администратор |
| `user1@cinema.ru` | `user123` | user | Тестовый пользователь (отзывы) |
| `user2@cinema.ru` | `user123` | user | Тестовый пользователь (отзывы) |
| `user3@cinema.ru` | `user123` | user | Тестовый пользователь (отзывы) |
| `user4@cinema.ru` | `user123` | user | Тестовый пользователь (отзывы) |
| `user5@cinema.ru` | `user123` | user | Тестовый пользователь (отзывы) |

### PostgreSQL (Docker / native)

| Параметр | Значение |
|----------|----------|
| Хост | `localhost` (native) / `postgres` (Docker-сеть) |
| Порт | `5432` |
| Пользователь | `postgres` |
| Пароль | `postgres` |
| База данных | `cinema` |

### Переменные окружения бэкенда (`go/etc/.env`)

| Переменная | Значение по умолчанию | Описание |
|------------|----------------------|----------|
| `DB_HOST` | `localhost` | Хост PostgreSQL |
| `DB_PORT` | `5432` | Порт PostgreSQL |
| `DB_USER` | `postgres` | Пользователь БД |
| `DB_PASSWORD` | `postgres` | Пароль БД |
| `DB_NAME` | `cinema` | Имя базы |
| `JWT_SECRET` | `your-very-secret-key` | Секрет для JWT и XOR-шифра |
| `PORT` | `8080` | Порт API |

### Авторизация (cookie + XOR > JWT)

- `POST /api/login` — устанавливает HttpOnly cookies:
  - `access_token` — 2 минуты (XOR-зашифрованный JWT)
  - `refresh_token` — 24 часа (XOR-зашифрованный JWT)
- `PATCH /api/access` — обновляет access по refresh-cookie (tray на фронте каждые 90 с)
- `POST /api/logout` — очищает cookies

### Формат ссылок на трейлеры (Кинопоиск, без YouTube)

Поле `trailer_url` в таблице `movies` должно содержать **прямую ссылку на видеофайл**, не embed-страницу.

| Формат | Пример | Плеер |
|--------|--------|-------|
| **MP4** (CDN Кинопоиска) | `https://kp.cdn.yandex.net/{hash}/trailer.mp4` | HTML5 `<video>` |
| **HLS** (m3u8) | `https://kp.cdn.yandex.net/{hash}/manifest.m3u8` | hls.js |

Постеры с Кинопоиска:

```
https://avatars.mds.yandex.net/get-kinopoisk-image/{id}/{hash}/220x330
```

> YouTube-embed ссылки **не поддерживаются** кастомным плеером.

### Стартовые данные

- **30 фильмов** с постерами Кинопоиска и прямыми MP4/HLS трейлерами
- **5 отзывов** на каждый фильм (150 записей)
- **10 закусок** в таблице `products`

---

## 2. Запуск

### 2.1) Docker-based

**Требования:** Docker, Docker Compose.

```bash
docker compose up --build
```

| Сервис | URL |
|--------|-----|
| Фронтенд (HTTPS) | https://localhost |
| API (через прокси) | https://localhost/api |
| API (напрямую) | http://localhost:8080/api |
| PostgreSQL | localhost:5432 |

> Примите самоподписанный SSL-сертификат в браузере.

```bash
docker compose down          # остановка
docker compose down -v       # сброс БД + пересоздание seed
docker compose up --build
```

### 2.2) Native-based

**Требования:** PostgreSQL 16+, Go 1.25+, Node.js 20+, npm.

#### База данных

```bash
psql -U postgres -c "CREATE DATABASE cinema;"
psql -U postgres -d cinema -f db/init.sql
psql -U postgres -d cinema -f db/seed_data.sql
```

#### Бэкенд

```bash
cd go
go mod tidy
go run .
```

#### Фронтенд

```bash
cd nginx
npm install
npm run dev
```

Dev-сервер: http://localhost:5173 (прокси `/api` → `:8080`).

---

## 3. Создатели

**nemesidaa**
