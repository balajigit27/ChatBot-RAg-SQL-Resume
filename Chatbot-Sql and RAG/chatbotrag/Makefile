.PHONY: help install dev test lint format clean docker-build docker-up docker-down deploy

help:
	@echo "LLM Chatbot Platform - Available commands:"
	@echo ""
	@echo "  install         - Install dependencies"
	@echo "  dev             - Start development server"
	@echo "  test            - Run tests"
	@echo "  lint            - Run linting"
	@echo "  format          - Format code"
	@echo "  clean           - Clean build artifacts"
	@echo "  docker-build    - Build Docker image"
	@echo "  docker-up       - Start Docker containers"
	@echo "  docker-down     - Stop Docker containers"
	@echo "  db-init         - Initialize database"
	@echo "  db-seed         - Seed sample data"
	@echo "  deploy          - Deploy to AWS"
	@echo ""

install:
	pip install -r requirements.txt

dev:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest backend/tests/ -v --cov=backend/app

lint:
	pylint backend/app
	black --check backend/app

format:
	black backend/app
	isort backend/app

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf .coverage
	rm -rf dist/
	rm -rf build/

docker-build:
	docker build -t chatbot-api:latest .

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

db-init:
	python backend/app/db/init_db.py

db-seed:
	python scripts/seed_data.py

logs:
	docker-compose logs -f api

ps:
	docker-compose ps

deploy:
	bash scripts/deploy_aws.sh

.DEFAULT_GOAL := help
