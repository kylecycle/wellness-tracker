# Wellness Tracker

A self-hosted family health and medication tracking app. Track daily medications, mood, activity, sleep, custom wellness items, and journal entries — with weekly and monthly trend views and a config import/export system.

Built with FastAPI + SQLite on the backend and React + Vite on the frontend. Runs as a single Docker container in production.

---

## Features

- Per-user daily logging: medications, mood, activity, sleep, custom items, journal
- Medication and custom item adherence tracking with historical logs
- Navigate past entries with previous/next day arrows
- Weekly and monthly trend views with averaged mood, activity, and sleep
- History view with daily, weekly, and monthly tabs
- Config import/export (JSON)
- Dark mode, light mode, and system default appearance setting
- Optional PIN protection per user
- Mobile-first responsive UI
- Versioned API with `/api/version` endpoint
- Structured JSON logging
- CLI for scripting and offline use

---

## Quick Start (Docker)

### 1. Clone the repo

```bash
git clone https://github.com/kylecycle/wellness-tracker.git
cd wellness-tracker
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
SECRET_KEY=replace-with-a-long-random-string
DATABASE_URL=sqlite:////data/wellness.db
ALLOWED_HOSTS=localhost,yourdomain.com
```

Generate a secure `SECRET_KEY`:

```bash
openssl rand -hex 32
```

### 3. Build and start

```bash
docker compose up -d --build
```

The app is now available at **http://localhost:8000**.

### 4. Check health

```bash
curl http://localhost:8000/health
# {"status":"ok","database":"ok"}
```

---

## Updating

```bash
git pull
docker compose up -d --build
```

The SQLite database is stored in a named Docker volume (`db-data`) and is preserved across updates and restarts.

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | *(required)* | Secret used for security. Use a long random string. |
| `DATABASE_URL` | `sqlite:////data/wellness.db` | SQLAlchemy database URL. Default path is inside the persistent Docker volume. |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated list of allowed hostnames. Add your domain here. |

---

## Navigation

The top bar contains:

- **User pills** — switch between family members
- **📝** — Entry page (today's log)
- **📊** — History page (trends and past entries)
- **⚙️** — Settings page (users, medications, custom items, appearance)

---

## Adding Users and Medications

### Via the UI

Go to the **Settings** page (⚙️) to add users, medications, and custom items. Each user section has:

- **Edit** — rename the user
- **Delete** — remove the user and all their data
- **+ Add User** button in the Users header
- Inline medication management with Edit / Deactivate / Reactivate controls

### Via the CLI

Open a shell in the running container:

```bash
docker compose exec app bash
```

Then use the `wellness` CLI:

```bash
# List users
wellness users list

# Add a user
wellness users create --name "Alice"

# Add a medication for user ID 1
wellness medications add --user 1 --name "Vitamin D"

# List medications for user 1
wellness medications list --user 1

# Deactivate a medication (preserves history)
# Use the Settings page in the UI, or PATCH /api/users/1/medications/{med_id}
```

### Adding Custom Wellness Items

Custom items (e.g. "8 glasses of water", "Walked 30 min") are managed per user in the **Settings** page, or added on-the-fly from the **Entry** page using the **＋** button next to the Custom Items section.

---

## Daily Logging

Open the app and select a user. On the **Entry** page:

- Use the **‹** / **›** arrows to navigate between dates, or pick a date directly
- Check off medications taken
- Check off custom items completed
- Select activity level (😵 😞 😐 🙂 😄)
- Select sleep quality (😵 😞 😐 🙂 😄)
- Select mood (😵 😞 😐 🙂 😄)
- Write a journal entry (auto-saved on blur)

All fields save automatically when changed — no Save button required.

### Via CLI

```bash
# Log today's entry
wellness entries log --user 1 --mood HAPPY --activity ACTIVE --journal "Felt good today"

# Log for a specific date
wellness entries log --user 1 --date 2026-03-15 --mood NEUTRAL --activity NORMAL

# Mark a medication as taken
wellness medications mark --user 1 --date 2026-03-28 --med 2 --taken

# View an entry
wellness entries show --user 1 --date 2026-03-28
```

**Mood values:** `VERY_SICK` | `SICK` | `NEUTRAL` | `HAPPY` | `VERY_HAPPY`
**Activity values:** `VERY_LAZY` | `LAZY` | `NORMAL` | `ACTIVE` | `VERY_ACTIVE`
**Sleep values:** `VERY_POOR` | `POOR` | `FAIR` | `GOOD` | `EXCELLENT`

---

## History

The **History** page (📊) has three views:

- **Daily** — one card per day showing mood, activity, sleep icons, medications taken (blue pills), custom items completed (purple pills), and journal excerpt
- **Weekly** — averaged mood, activity, and sleep per week shown as icon + score (e.g. 🙂 4.0)
- **Monthly** — same as weekly but broken down within a selected month

---

## Appearance

Open **Settings** (⚙️) and scroll to the **Appearance** section to choose:

- ☀️ **Light** — always light mode
- 🌙 **Dark** — always dark mode
- 💻 **System** — follows your device's preference

---

## Config Import

In **Settings** (⚙️), click **📥 Import Config** to bulk-import users, medications, and custom items from a JSON file. You can drag and drop a file, browse for one, or paste the JSON directly.

Example format:

```json
{
  "families": [{
    "name": "My Family",
    "users": [{
      "name": "Alice",
      "medications": [{"name": "Vitamin D"}],
      "custom_items": [{"name": "8 glasses of water"}]
    }]
  }]
}
```

---

## Reverse Proxy

In production, the Docker container serves both the API and the pre-built frontend from a single process on port 8000. To expose it on a domain with HTTPS, place it behind Nginx or Caddy.

### Nginx example

```nginx
server {
    listen 80;
    server_name wellness.example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name wellness.example.com;

    ssl_certificate     /etc/ssl/certs/wellness.example.com.crt;
    ssl_certificate_key /etc/ssl/private/wellness.example.com.key;

    location / {
        proxy_pass         http://localhost:8000;
        proxy_set_header   Host $host;
        proxy_set_header   X-Real-IP $remote_addr;
        proxy_set_header   X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto $scheme;
    }
}
```

### Caddy example

```caddyfile
wellness.example.com {
    reverse_proxy localhost:8000
}
```

Caddy handles HTTPS automatically via Let's Encrypt.

Remember to add your domain to `ALLOWED_HOSTS` in `.env`.

---

## Backup and Restore

The database lives in a Docker named volume. To back it up:

```bash
docker run --rm \
  -v wellness-tracker_db-data:/data \
  -v $(pwd):/backup \
  busybox tar czf /backup/wellness-backup-$(date +%F).tar.gz /data
```

To restore:

```bash
docker run --rm \
  -v wellness-tracker_db-data:/data \
  -v $(pwd):/backup \
  busybox tar xzf /backup/wellness-backup-2026-03-28.tar.gz -C /
```

---

## API

The REST API is available at `/api/`. Interactive docs are at:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

Key endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/version` | App version |
| GET | `/api/users` | List users |
| POST | `/api/users` | Create user |
| DELETE | `/api/users/{id}` | Delete user and all data |
| GET | `/api/users/{id}/medications` | List medications |
| POST | `/api/users/{id}/medications` | Add medication |
| PATCH | `/api/users/{id}/medications/{med_id}` | Update/deactivate medication |
| GET | `/api/users/{id}/entries/{date}` | Get daily entry |
| POST | `/api/users/{id}/entries` | Create daily entry |
| PATCH | `/api/users/{id}/entries/{date}` | Update daily entry |
| DELETE | `/api/users/{id}/entries/{date}` | Delete daily entry |
| PATCH | `/api/users/{id}/entries/{date}/medications/{med_id}` | Mark medication taken |
| GET | `/api/users/{id}/history/daily` | Daily history (`?start=&end=`) |
| GET | `/api/users/{id}/history/weekly` | Weekly averages (`?start=&end=`) |
| GET | `/api/users/{id}/history/monthly` | Monthly breakdown (`?year=&month=`) |
| GET | `/health` | Health check |

---

## Development

See [`.devcontainer/devcontainer.json`](.devcontainer/devcontainer.json) for the VS Code Dev Container setup, which provides a full local development environment with hot reload for both frontend and backend.

### Manual setup

**Backend:**
```bash
cd backend
uv sync --extra dev
alembic upgrade head
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend** (separate terminal):
```bash
cd frontend
npm install
npm run dev
```

**Tests:**
```bash
cd backend && uv run pytest
```

**Lint / type check:**
```bash
uv run ruff check .
uv run mypy .
```

### Bumping the version

The version is defined in two places and should be kept in sync:

- `backend/pyproject.toml` — `version` field under `[project]`
- `frontend/package.json` — `"version"` field

The backend exposes the current version at `GET /api/version`, and the Settings page displays both frontend and backend versions.

---

## License

MIT
