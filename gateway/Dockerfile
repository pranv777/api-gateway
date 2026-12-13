FROM python:3.12-slim AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /srv

COPY gateway/pyproject.toml gateway/constraints.txt ./
RUN --mount=type=cache,id=api-gateway-pip,target=/root/.cache/pip,sharing=locked \
    env -u PIP_NO_CACHE_DIR pip install --timeout 120 --retries 5 --constraint constraints.txt .

COPY gateway/app ./app
COPY gateway/migrations ./migrations
COPY gateway/alembic.ini ./
COPY gateway/benchmarks ./benchmarks

RUN useradd --create-home --uid 10001 appuser \
    && chown -R appuser:appuser /srv
USER appuser
EXPOSE 8000
CMD ["uvicorn", "--factory", "app.main:create_app", "--host", "0.0.0.0", "--port", "8000"]

# Lean test runner; local integration checks do not need lint/type-check binaries.
FROM base AS tests
USER root
RUN --mount=type=cache,id=api-gateway-pip,target=/root/.cache/pip,sharing=locked \
    env -u PIP_NO_CACHE_DIR pip install --timeout 120 --retries 5 --constraint constraints.txt \
    pytest pytest-asyncio pytest-cov
COPY --chown=appuser:appuser gateway/tests ./tests
USER appuser
CMD ["pytest"]

# Optional image containing all development tools for the original Compose commands.
FROM tests AS dev
USER root
RUN --mount=type=cache,id=api-gateway-pip,target=/root/.cache/pip,sharing=locked \
    env -u PIP_NO_CACHE_DIR pip install --timeout 120 --retries 5 --constraint constraints.txt ".[dev]"
USER appuser
