.PHONY: install run test coverage

install:
	python3 -m venv .venv
	. .venv/bin/activate && pip install --upgrade pip && pip install -r requirements.txt

run:
	. .venv/bin/activate && python app.py

test:
	. .venv/bin/activate && pytest

coverage:
	. .venv/bin/activate && pytest --cov=app --cov=config --cov-report=term-missing
