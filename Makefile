.PHONY: all dev build install clean

all: dev

# ── Backend ─────────────────────────────────────────────────────

backend-deps:
	cd backend && source venv/bin/activate && pip install -e .

backend-dev:
	cd backend && source venv/bin/activate && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

backend-start:
	cd backend && source venv/bin/activate && uvicorn app.main:app --host 0.0.0.0 --port 8000

backend-check:
	cd backend && source venv/bin/activate && python -c "from app.main import app; print('OK')"

# ── Frontend ────────────────────────────────────────────────────

frontend-deps:
	cd frontend && npm install

frontend-dev:
	cd frontend && npx vite --host 0.0.0.0 --port 3000

frontend-build:
	cd frontend && npx vite build

frontend-preview:
	cd frontend && npx vite preview --host 0.0.0.0 --port 3000

# ── Combined ────────────────────────────────────────────────────

dev:
	@echo "Starting backend + frontend..."
	@trap 'kill 0' EXIT; \
		$(MAKE) backend-dev & \
		$(MAKE) frontend-dev & \
		wait
