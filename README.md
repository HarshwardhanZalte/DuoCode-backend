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

## 🎮 Features

| Feature | Tech |
|---------|------|
| 🔐 JWT Authentication | DRF SimpleJWT |
| 💬 Real-time Chat | Django Channels + WebSocket |
| ✍️ Typing Indicator | WebSocket broadcast |
| ✅ Message Status (sent/seen) | WebSocket |
| 😀 Reactions / Reply / Edit / Delete / Pin / Forward | WebSocket |
| 🖥️ Code Editor | Monaco Editor |
| ▶️ Code Execution (Python/JS/C++) | Subprocess sandbox |
| 🔁 Real-time Task Board | WebSocket + @dnd-kit |
| 📁 File Sharing | Django FileField + drag-and-drop |
| 📞 Voice Call | WebRTC P2P |
| 📹 Video Call | WebRTC P2P |
| 🖥️ Screen Share | getDisplayMedia() |
| 🌙 Futuristic Dark UI | Tailwind CSS + Framer Motion |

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

## ⌨️ Keyboard Shortcuts (Code Editor)

| Shortcut | Action |
|----------|--------|
| `Ctrl+S` | Save session |
| `Ctrl+Enter` | Run code |

---

Built with ❤️ for developers — private, fast, beautiful.
