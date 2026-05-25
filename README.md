# ⚡ DuoCode - Private Developer Collaboration Platform

A **full-stack, real-time private workspace** for developers. Built with futuristic dark UI, featuring live chat, collaborative code editing, voice/video calls, file sharing, and Kanban task management.

---

### 1. Start Redis (via Docker)

```bash
docker run -d --name duocode-redis -p 6379:6379 redis:7-alpine
```

---

### 2. Backend Setup

```bash
cd backend

# Copy env file and fill in values
copy .env.example .env

# Install dependencies (already done if you ran pip install earlier)
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create the two predefined users (reads from .env)
python manage.py create_users

# Start the Django ASGI server
python -m daphne -p 8000 duocode.asgi:application
```

---

### 3. Optional: Full Docker Setup

```bash
# Copy env file and fill in values
copy .env.example .env

# Start Redis + Backend via Docker
docker compose up -d

```

---

## 🔑 Environment Variables

### Backend (`.env`)
```env
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_URL=sqlite:///db.sqlite3   # or Supabase PostgreSQL URL
REDIS_URL=redis://localhost:6379
CORS_ALLOWED_ORIGINS=http://localhost:5173
USER1_USERNAME=you
USER1_PASSWORD=your-password
USER2_USERNAME=brother
USER2_PASSWORD=his-password
```
---

Built with ❤️ for developers — private, fast, beautiful.
