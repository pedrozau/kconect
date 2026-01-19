.PHONY: install run scan clean docker-build docker-up

install:
	pip install -r requirements.txt

run:
	flask run --host=0.0.0.0 --port=5000

scan:
	flask scan-videos

thumbnails:
	flask generate-thumbnails

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

test:
	pytest
