.PHONY: install test run web docker-up docker-down yamcs-up yamcs-down yamcs-sim yamcs-sim-birds baseline populate-birds replay-birds sources replay-yamcs

HOST ?= localhost:8090

install:
	uv sync --extra dev --extra yamcs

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

yamcs-up:
	docker compose --profile yamcs up --build

yamcs-down:
	docker compose --profile yamcs down

yamcs-sim:
	uv run python yamcs/sim/send_eps_packets.py --mode golden

yamcs-sim-birds:
	uv run python yamcs/sim/send_eps_packets.py --mode birds --first-row 2 --last-row 21

baseline:
	uv run python scripts/check_baseline.py

populate-birds:
	uv run python scripts/populate_birds.py

replay-birds:
	uv run avion replay-birds data/raw/birds/67ad4435c5329abde65afc16e30d725cd5f2653c/UGUISU.xlsx --first-row 2 --last-row 101

sources:
	uv run avion sources

replay-yamcs:
	uv run avion replay-yamcs --instance $(INSTANCE) --host $(HOST) --parameter $(PARAMETER) --start $(START) --stop $(STOP)
