.PHONY: install test run web docker-up docker-down

install:
	uv sync --extra dev

test:
	uv run pytest

run:
	uv run avion info

web:
	uv run avion-web

docker-up:
	docker compose up --build

docker-down:
	docker compose down

