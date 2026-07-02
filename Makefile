# TalentLens Development Automation Makefile

.PHONY: install setup dev dev-backend dev-frontend test test-backend test-frontend docker-up docker-down clean lint format

# Colors
BLUE=\033[0;34m
NC=\033[0m

# Dynamic VENV path resolving
VENV_PATH := $(shell if echo "$(CURDIR)" | grep -q ":"; then echo "$(HOME)/talentlens_venv"; else echo ".venv"; fi)

install:
	@echo "$(BLUE)Installing monorepo dependencies...$(NC)"
	npm install
	@echo "$(BLUE)Installing python dependencies...$(NC)"
	python3 -m venv $(VENV_PATH)
	$(VENV_PATH)/bin/pip install --upgrade pip
	$(VENV_PATH)/bin/pip install -r requirements.txt
	$(VENV_PATH)/bin/pip install -e .[dev]
	@echo "$(BLUE)Installing frontend dependencies...$(NC)"
	cd frontend && npm install

setup: install
	@echo "$(BLUE)Setting up local development environments...$(NC)"
	cp .env.example .env || true
	cp .env.example backend/.env || true
	cp .env.example frontend/.env || true

dev:
	@echo "$(BLUE)Starting all services...$(NC)"
	npm run dev

dev-backend:
	@echo "$(BLUE)Starting Backend FastAPI...$(NC)"
	$(VENV_PATH)/bin/uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	@echo "$(BLUE)Starting Frontend React Vite...$(NC)"
	cd frontend && npm run dev

test: test-backend test-frontend

test-backend:
	@echo "$(BLUE)Running Backend Tests...$(NC)"
	$(VENV_PATH)/bin/pytest backend/

test-frontend:
	@echo "$(BLUE)Running Frontend Tests...$(NC)"
	cd frontend && npm run test

docker-up:
	@echo "$(BLUE)Starting Docker environment...$(NC)"
	docker-compose up --build

docker-down:
	@echo "$(BLUE)Stopping Docker environment...$(NC)"
	docker-compose down

lint:
	@echo "$(BLUE)Running code linting...$(NC)"
	$(VENV_PATH)/bin/ruff check backend/
	cd frontend && npm run lint

format:
	@echo "$(BLUE)Formatting code...$(NC)"
	$(VENV_PATH)/bin/black backend/
	$(VENV_PATH)/bin/isort backend/

clean:
	@echo "$(BLUE)Cleaning build and cache files...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name "dist" -exec rm -rf {} +
	find . -type d -name "build" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	find . -type d -name "node_modules" -exec rm -rf {} +
	find . -type d -name "frontend/dist" -exec rm -rf {} +
