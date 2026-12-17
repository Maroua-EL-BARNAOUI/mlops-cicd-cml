PYTHON ?= python
MODE ?= quick
OUT ?= reports/$(MODE)
MATRIX ?= artifacts/matrix-$(MODE)

.PHONY: install lint test data baseline sweep report gate
install:
	$(PYTHON) -m pip install -r requirements-dev.txt

lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .

test:
	$(PYTHON) -m pytest --cov=src --cov-report=term-missing --cov-report=xml:artifacts/coverage.xml

data:
	$(PYTHON) -m src.data

baseline:
	$(PYTHON) -m src.reference --output artifacts/reference-candidate

sweep:
	$(PYTHON) -m src.aggregate_results sweep --mode $(MODE) --matrix-dir $(MATRIX)

report:
	$(PYTHON) -m src.generate_report --mode $(MODE) --matrix-dir $(MATRIX) --output $(OUT)

gate:
	$(PYTHON) -m src.quality_gate --enforce $(OUT)/gate.json
