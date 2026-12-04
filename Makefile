.PHONY: install test run web docker-up docker-down baseline populate-birds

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

baseline:
	uv run python scripts/check_baseline.py

populate-birds:
	uv run python scripts/populate_birds.py
