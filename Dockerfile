FROM dailyco/pipecat-base:latest-py3.13

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-dev

COPY ./data data
COPY ./ingest.py ingest.py
RUN /app/.venv/bin/python ingest.py

COPY ./novacart_bot novacart_bot
COPY ./bot.py bot.py
