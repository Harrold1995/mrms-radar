# ---------- build frontend ----------
FROM node:20-alpine AS fe
WORKDIR /fe
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# ---------- backend ----------
FROM python:3.12-slim-bookworm AS be

RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc g++ ca-certificates \
    libeccodes0 libeccodes-dev \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY backend/ /app/
RUN mkdir -p /app/static
COPY --from=fe /fe/dist/ /app/static/

EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
