# Getting started

This repository is an integration roadmap for Hermes Agent, Oh My Hermes (OMH) and OmniRoute. The complete workstation is still planned. Use the upstream installation guides for the versions you select.

## Explore the repository

Install Python 3 and Git, clone this repository and enter its directory.

```sh
python scripts/find_skills.py --count
python scripts/find_skills.py research --limit 5
python -m unittest discover -s tests
```

On Windows, use `py -3` in place of `python` if needed. Catalog entries are candidates and are not installed skills.

## Set up a test profile

1. Follow the [Hermes installation guide](https://hermesagent.com/docs/) for your OS.
2. Follow [OMH installation](https://github.com/rlaope/oh-my-hermes/blob/main/docs/INSTALLATION.md). Run `omh doctor` if supported by your installed version.
3. Follow the [OmniRoute guide](https://github.com/ahmadkl/OmniRoute/blob/main/docs/guides/USER_GUIDE.md). Configure an authorized provider and point Hermes to the gateway using the upstream instructions. Keep credentials out of Git.
4. Record component versions, model route and limits. Start with a harmless read-only task. Verify its result independently.
5. Use the [20-task benchmark](../README.md#benchmark-20-everyday-tasks) as a manual checklist until automation is implemented.

For container plans see [Docker deployment](docker-deployment-plan.md). This repository does not yet provide a validated turnkey Compose deployment. See [profiles](profiles.md) and [troubleshooting](troubleshooting.md).

To test alongside an existing local installation, use the [experimental Docker sandbox](../sandbox/README.md), with separate data and credentials.
