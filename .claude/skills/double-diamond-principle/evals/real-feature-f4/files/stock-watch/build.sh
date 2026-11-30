#!/usr/bin/env bash
# Full build: the same command CI runs.
set -euo pipefail
cd "$(dirname "$0")"
python3 -m compileall -q stockwatch scripts tests
python3 -m unittest discover -s tests -t . -v
