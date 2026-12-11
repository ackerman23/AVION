FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim@sha256:e5b65587bce7de595f299855d7385fe7fca39b8a74baa261ba1b7147afa78e58

ENV PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    VIRTUAL_ENV=/app/.venv \
    PATH=/app/.venv/bin:/usr/local/bin:/usr/bin:/bin

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --extra yamcs --no-install-project

COPY README.md ./
COPY src ./src
RUN uv sync --frozen --no-dev --extra yamcs

RUN printf 'avion:x:10001:10001::/home/avion:/bin/sh\n' >> /etc/passwd \
  && printf 'avion:x:10001:\n' >> /etc/group \
  && mkdir -p /home/avion \
  && chown 10001:10001 /home/avion
USER avion

EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=5s --start-period=10s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=5).read()"]

CMD ["avion-web"]
