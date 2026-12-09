.DEFAULT_GOAL := help
PROFILE ?= default
export PROFILE APPLICATION_ROOT

.PHONY: help setup validate validate-adoption test verify bootstrap-user antislop-install antislop-status antislop-update antislop-remove check-python

help:
	@printf '%s\n' \
		'make help                              Show available commands' \
		'make setup                             Check prerequisites and validate the local kit' \
		'make validate                          Run static repository integrity checks' \
		'make validate-adoption APPLICATION_ROOT=/path/to/app  Check adopted project configuration offline' \
		'make test                              Run the complete automated test suite' \
		'make verify                            Verify the current environment read-only' \
		'make bootstrap-user                    Prepare the non-root account and pinned runtimes' \
		'make antislop-install                  Install the default Anti-slop profile' \
		'make antislop-install PROFILE=extended Install the extended Anti-slop profile' \
		'make antislop-status                   Verify the local installation offline' \
		'make antislop-update                   Reconcile the installed profile with the approved pin' \
		'make antislop-remove                   Remove the verified local installation'

check-python:
	@command -v python3 >/dev/null || { printf '%s\n' 'Python 3.11 or newer (python3) is required.' >&2; exit 1; }

setup: check-python
	@command -v git >/dev/null || { printf '%s\n' 'Git is required for the repository inventory.' >&2; exit 1; }
	@python3 -B -E -s scripts/setup/validate-kit.py

validate: check-python
	@python3 -B -E -s scripts/setup/validate-kit.py

validate-adoption: check-python
	@python3 -B -E -s scripts/setup/validate-kit.py --application-root "$$APPLICATION_ROOT"

test: check-python
	@python3 -B -E -s -m unittest discover -s tests

verify:
	@./scripts/setup/verify-environment.sh

bootstrap-user:
	@./scripts/setup/bootstrap-user.sh

antislop-install: check-python
	@python3 scripts/extensions/antislop.py install --profile "$$PROFILE"

antislop-status: check-python
	@python3 scripts/extensions/antislop.py status || { result=$$?; [ "$$result" -eq 3 ] || exit "$$result"; }

antislop-update: check-python
	@python3 scripts/extensions/antislop.py update

antislop-remove: check-python
	@python3 scripts/extensions/antislop.py remove
