.PHONY: install test run web docker-up docker-down baseline populate-birds replay-birds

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

replay-birds:
	uv run avion replay-birds data/raw/birds/67ad4435c5329abde65afc16e30d725cd5f2653c/UGUISU.xlsx --first-row 2 --last-row 101
