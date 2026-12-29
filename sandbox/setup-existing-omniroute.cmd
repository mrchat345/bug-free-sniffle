@echo off
setlocal
cd /d "%~dp0"
docker info >nul 2>&1
if errorlevel 1 (
  echo Start Docker Desktop, then run this script again.
  exit /b 1
)
docker image inspect hermes-sandbox:local >nul 2>&1
if errorlevel 1 (
  echo Building the Hermes sandbox image...
  docker compose -f compose.external.yaml build hermes
  if errorlevel 1 exit /b 1
)
echo Configure a custom OpenAI-compatible endpoint.
echo Base URL: http://host.docker.internal:20128/v1
echo Use your existing OmniRoute API key and an exact model or combo ID.
docker compose -f compose.external.yaml run --rm --no-deps hermes hermes setup
if errorlevel 1 exit /b 1
docker compose -f compose.external.yaml run --rm --no-deps hermes omh setup --no-interactive --json
if errorlevel 1 exit /b 1
echo Start chat with:
echo docker compose -f compose.external.yaml run --rm --no-deps hermes hermes chat
