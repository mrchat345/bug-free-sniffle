#!/usr/bin/env python3
"""Print a minimal, local diagnostic report. No commands are executed."""
import json
import platform
import shutil
import sys


def report():
    return {
        "format_version": 1,
        "os_family": platform.system(),
        "python": ".".join(map(str, sys.version_info[:3])),
        "commands_on_path": {
            name: shutil.which(name) is not None
            for name in ("git", "hermes", "omh", "docker")
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
