FROM node:22-bookworm-slim AS frontend
WORKDIR /web
COPY web/package.json web/package-lock.json web/.npmrc ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY web/ ./
ENV NUXT_STATIC=true NUXT_PUBLIC_API_BASE=/
RUN npm run generate

FROM python:3.12-slim
WORKDIR /app
COPY api/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY api/ ./
COPY --from=frontend /web/.output/public /app/public
ENV STATIC_DIR=/app/public XARAJAT_DB=/data/xarajat.db PORT=10000 PYTHONUNBUFFERED=1
EXPOSE 10000
CMD ["python", "main.py"]
