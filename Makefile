PYTHON ?= python3
export PYTHONPATH := src

.PHONY: test demo validate catalog plan

test:
	$(PYTHON) -m unittest discover -s tests -v

demo:
	$(PYTHON) -m multicloud demo

validate:
	$(PYTHON) -m multicloud validate

catalog:
	$(PYTHON) -m multicloud catalog

plan:
	$(PYTHON) -m multicloud plan --input examples/web-api.json
