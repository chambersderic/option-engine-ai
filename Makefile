SHELL := /bin/bash

# Server starting commands
up:
	@echo --------------------------------------------
	@echo "Starting server..."
	@echo --------------------------------------------
	docker compose up

up-build:
	@echo --------------------------------------------
	@echo "Building and starting server..."
	@echo --------------------------------------------
	docker compose up --build

stop:
	@echo --------------------------------------------
	@echo "Stoping server..."
	@echo --------------------------------------------
	docker compose stop

down-remove-state:
	@echo --------------------------------------------
	@echo "Stoping and removing server state..."
	@echo --------------------------------------------
	docker compose down

build:
	@echo --------------------------------------------
	@echo "Building docker containers..."
	@echo --------------------------------------------
	docker compose build

build-no-cache:
	@echo --------------------------------------------
	@echo "Building docker containers with no cache..."
	@echo --------------------------------------------
	docker compose build --no-cache

# Docker commands.
docker-exec:
	@echo --------------------------------------------
	@echo "Executing command in docker container..."
	@echo --------------------------------------------
	docker compose exec nova-api-subgraph-server-template bash

# Unit testing.
test:
	@echo --------------------------------------------
	@echo "Running unit tests..."
	@echo --------------------------------------------
	pytest ${path}

test-coverage:
	@echo --------------------------------------------
	@echo "Running unit tests with coverage..."
	@echo --------------------------------------------
	pytest app/tests --cov --cov-config=app/tests/.coveragerc

# Local first time setup.
setup-local: create-local-files

create-local-files:
	@echo --------------------------------------------
	@echo "Creating local files..."
	@echo --------------------------------------------
	cp .env.example ./app/.env
