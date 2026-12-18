FROM python:3.12-slim

WORKDIR /workspace

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY backend/requirements.txt /workspace/backend/requirements.txt
COPY ai-engine/requirements.txt /workspace/ai-engine/requirements.txt

RUN pip install --no-cache-dir -r /workspace/backend/requirements.txt

COPY ai-engine /workspace/ai-engine
COPY backend /workspace/backend
COPY test-data /workspace/test-data

WORKDIR /workspace/backend

RUN useradd --create-home appuser && chown -R appuser:appuser /workspace
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=3)"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
