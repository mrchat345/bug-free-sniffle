#!/bin/sh
# Run from sandbox/. Tests a disposable stack with no provider credentials.
set -eu
docker compose config --quiet
docker compose build hermes
docker compose run --rm -T --no-deps hermes hermes --version
docker compose run --rm -T --no-deps hermes omh --version
docker compose run --rm -T --no-deps hermes omh setup --no-interactive --json
docker compose run --rm -T --no-deps hermes sh -ec 'test "$(id -u)" = 10000; mkdir -p /opt/data/workspace; printf test > /opt/data/workspace/.sandbox-smoke'
docker compose run --rm -T --no-deps hermes sh -ec 'test "$(cat /opt/data/workspace/.sandbox-smoke)" = test; test -d /opt/data/plugins/omh; rm /opt/data/workspace/.sandbox-smoke'
