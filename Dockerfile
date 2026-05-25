FROM python:3.11-slim

WORKDIR /app

# Install system deps for C++ execution
RUN apt-get update && apt-get install -y \
    gcc g++ nodejs npm \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python manage.py collectstatic --noinput || true

EXPOSE 8000

CMD ["daphne", "-b", "0.0.0.0", "-p", "8000", "duocode.asgi:application"]
