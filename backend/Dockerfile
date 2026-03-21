FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Mount your local .cache here to persist graphs across runs:
# docker run -v $(pwd)/.cache:/app/.cache -p 8000:8000 funpath-backend
VOLUME ["/app/.cache"]

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
