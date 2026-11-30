#!/usr/bin/env bash
# Builds the test's git repo, with its commit history, in the current directory.
set -eu
bash "$(dirname "$0")/files/setup-repo.sh"
