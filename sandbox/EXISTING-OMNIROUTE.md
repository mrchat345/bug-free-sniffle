# Use an existing OmniRoute instance

On Windows with Docker Desktop, from the `sandbox` folder run

```cmd
setup-existing-omniroute.cmd
```

This uses the existing Hermes image if present and builds it if missing.
It runs only Hermes and OMH. It does not start, stop or rebuild OmniRoute or Redis.
The Hermes data volume is shared with the standard sandbox project, so existing
sandbox Hermes settings persist. Your host Hermes installation is not mounted.

In Hermes setup choose a custom OpenAI-compatible endpoint. Enter
`http://host.docker.internal:20128/v1`, the API key from your existing
OmniRoute, and the exact model or combo ID configured there. Change the port
if your existing installation uses a different published port. Keep keys
private. If the wizard does not offer a custom endpoint, check the full
setup/provider menu or use `hermes model` inside the same Compose service.

To chat after setup

```cmd
docker compose -f compose.external.yaml run --rm --no-deps hermes hermes chat
```

To check connectivity without sending a key

```cmd
docker compose -f compose.external.yaml run --rm --no-deps hermes python3 -c "import urllib.request; print(urllib.request.urlopen('http://host.docker.internal:20128/', timeout=10).status)"
```

An HTTP error indicates the server answered; a connection error suggests
checking the published port and Docker Desktop networking. A response from
the root URL does not verify API authentication or model availability.
