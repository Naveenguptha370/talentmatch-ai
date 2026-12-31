.PHONY: migrate test-backend test-frontend build-frontend docker-up docker-down

migrate:
	cd backend && alembic upgrade head

test-backend:
	cd backend && pytest -v

test-frontend:
	cd frontend && npm run test

build-frontend:
	cd frontend && npm run build

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down
