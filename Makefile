.PHONY: install dev build test clean run

install:
	pip install -r requirements-dev.txt
	npm install

dev:
	npx tailwindcss -i app/static/css/input.css -o app/static/css/tailwind.css --watch &
	flask run --port 5002 --debug

build:
	npx tailwindcss -i app/static/css/input.css -o app/static/css/tailwind.css --minify

run:
	flask run --port 5002

test:
	pytest tests/ -v --cov=app

clean:
	rm -rf __pycache__ .pytest_cache
	rm -rf app/**/__pycache__
	rm -rf data/cache/*
	find . -type f -name '*.pyc' -delete

db-init:
	python scripts/init_db.py

db-seed:
	python scripts/seed.py

tunnel:
	npx localtunnel --port 5002 --subdomain aceh-tengah-video

docker-build:
	docker-compose -f deploy/docker-compose.yml build

docker-up:
	docker-compose -f deploy/docker-compose.yml up -d
