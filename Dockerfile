
FROM node:22-slim AS frontend
WORKDIR /app/make-prototype
COPY make-prototype/package.json make-prototype/pnpm-lock.yaml ./
RUN corepack enable && corepack pnpm install --frozen-lockfile
COPY make-prototype/ ./
COPY .figma/ /app/.figma/
RUN corepack pnpm run build

FROM python:3.13-slim AS runtime
WORKDIR /app
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY app.py ./
COPY scheme_navigator ./scheme_navigator
COPY --from=frontend /app/make-prototype/dist ./make-prototype/dist
ENV PYTHONUNBUFFERED=1
CMD ["sh", "-c", "exec uvicorn scheme_navigator.api:app --host 0.0.0.0 --port ${PORT:-8000}"]
