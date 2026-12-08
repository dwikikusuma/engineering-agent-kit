.DEFAULT_GOAL := help
PROFILE ?= default
export PROFILE

.PHONY: help setup antislop-install antislop-status antislop-update antislop-remove check-python

help:
	@printf '%s\n' \
		'make help                              Show available commands' \
		'make setup                             Check prerequisites and validate the local kit' \
		'make antislop-install                  Install the default Anti-slop profile' \
		'make antislop-install PROFILE=extended Install the extended Anti-slop profile' \
		'make antislop-status                   Verify the local installation offline' \
		'make antislop-update                   Reconcile the installed profile with the approved pin' \
		'make antislop-remove                   Remove the verified local installation'

check-python:
	@command -v python3 >/dev/null || { printf '%s\n' 'Python 3.11 or newer (python3) is required.' >&2; exit 1; }

setup: check-python
	@python3 scripts/extensions/antislop.py check

antislop-install: check-python
	@python3 scripts/extensions/antislop.py install --profile "$$PROFILE"

antislop-status: check-python
	@python3 scripts/extensions/antislop.py status || { result=$$?; [ "$$result" -eq 3 ] || exit "$$result"; }

antislop-update: check-python
	@python3 scripts/extensions/antislop.py update

antislop-remove: check-python
	@python3 scripts/extensions/antislop.py remove
