# Full build: the same command a future CI job should call.
VENV ?= .venv
PYTHON ?= python3
STAMP := $(VENV)/.installed
WEB_STAMP := web/node_modules/.installed

.PHONY: check
check: $(STAMP) $(WEB_STAMP)
	$(VENV)/bin/python -m pytest
	cd web && npm test
	cd web && npm run build

$(STAMP): pyproject.toml
	$(PYTHON) -m venv $(VENV)
	$(VENV)/bin/python -m pip install --quiet --upgrade pip
	$(VENV)/bin/python -m pip install --quiet -e '.[test]'
	touch $(STAMP)

$(WEB_STAMP): web/package-lock.json
	cd web && npm ci --no-fund --no-audit
	touch $(WEB_STAMP)
