.PHONY: help check docs-fmt docs-check text-check skills-check

PYTHON ?= python3

help: ## list targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-12s %s\n", $$1, $$2}'

check: docs-check text-check skills-check ## everything CI runs

docs-fmt: ## align every Markdown table in place
	git ls-files -z '*.md' | xargs -0 $(PYTHON) scripts/align-tables.py

docs-check: ## tables aligned, rows of 100 characters or less
	git ls-files -z '*.md' | xargs -0 $(PYTHON) scripts/align-tables.py --check

text-check: ## English only, no em-dash, LF line ends
	$(PYTHON) scripts/check-text.py

skills-check: ## every skills/*/SKILL.md against the Agent Skills spec, and the manifests
	$(PYTHON) scripts/check-skills.py
