FROM python:3.10-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY frontend ./frontend

EXPOSE 10000

CMD ["sh", "-c", "python -m waitress --listen=127.0.0.1:8001 backend.soap.calculation_service:wsgi_application & sleep 2 && exec python -m uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
