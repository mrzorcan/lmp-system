.PHONY: help install install-frontend install-backend dev dev-frontend dev-backend build docker-up docker-down docker-build test clean

help:
	@echo "LMP - Line Maintenance Planning System"
	@echo ""
	@echo "Available commands:"
	@echo "  make install              - Install all dependencies"
	@echo "  make install-frontend     - Install frontend dependencies"
	@echo "  make install-backend      - Install backend dependencies"
	@echo "  make dev                  - Run both frontend and backend in development mode"
	@echo "  make dev-frontend         - Run frontend in development mode"
	@echo "  make dev-backend          - Run backend in development mode"
	@echo "  make build                - Build frontend for production"
	@echo "  make docker-build         - Build Docker images"
	@echo "  make docker-up            - Start Docker containers"
	@echo "  make docker-down          - Stop Docker containers"
	@echo "  make docker-logs          - View Docker logs"
	@echo "  make test                 - Run tests"
	@echo "  make clean                - Clean build artifacts and cache"

install: install-frontend install-backend
	@echo "✓ All dependencies installed"

install-frontend:
	@echo "Installing frontend dependencies..."
	@cd frontend && npm install

install-backend:
	@echo "Installing backend dependencies..."
	@cd backend && pip install -r requirements.txt

dev: dev-frontend dev-backend
	@echo "✓ Both services are running"

dev-frontend:
	@echo "Starting frontend on http://localhost:5173"
	@cd frontend && npm run dev

dev-backend:
	@echo "Starting backend on http://localhost:8000"
	@cd backend && python app.py

build:
	@echo "Building frontend for production..."
	@cd frontend && npm run build
	@echo "✓ Frontend built successfully"

docker-build:
	@echo "Building Docker images..."
	@docker-compose build
	@echo "✓ Docker images built"

docker-up:
	@echo "Starting Docker containers..."
	@docker-compose up -d
	@echo "✓ Services are running"
	@echo "  Frontend:  http://localhost:5173"
	@echo "  Backend:   http://localhost:8000"

docker-down:
	@echo "Stopping Docker containers..."
	@docker-compose down
	@echo "✓ Services stopped"

docker-logs:
	@docker-compose logs -f

docker-ps:
	@docker-compose ps

test:
	@echo "Running tests..."
	@cd backend && python -m pytest
	@cd frontend && npm run test

clean:
	@echo "Cleaning build artifacts..."
	@rm -rf frontend/dist
	@rm -rf frontend/node_modules
	@rm -rf backend/__pycache__
	@rm -rf backend/.pytest_cache
	@find . -type d -name "__pycache__" -exec rm -r {} +
	@find . -type f -name "*.pyc" -delete
	@echo "✓ Cleanup complete"

.DEFAULT_GOAL := help
