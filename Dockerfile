FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 reviewer && mkdir /app/reports && chown reviewer /app/reports
COPY api.py dashboard.py dashboard.html gate.py trivy_adapter.py ./
COPY engine/ engine/
COPY config/ config/
COPY examples/ examples/
COPY demo/ demo/
USER reviewer
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
