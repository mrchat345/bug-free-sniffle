"""Create sandbox-only credentials once. No existing files are overwritten."""
from pathlib import Path
import os
import secrets


def initialize(path: Path) -> bool:
    content = (
        "# Local sandbox credentials. Do not commit.\n"
        f"SANDBOX_JWT_SECRET={secrets.token_hex(48)}\n"
        f"SANDBOX_API_KEY_SECRET={secrets.token_hex(32)}\n"
        f"SANDBOX_INITIAL_PASSWORD={secrets.token_urlsafe(24)}\n"
        "SANDBOX_DASHBOARD_PORT=21128\n"
        "SANDBOX_API_PORT=21129\n"
    )
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(content)
    return True


if __name__ == "__main__":
    path = Path(__file__).resolve().with_name(".env")
    print("Created sandbox/.env" if initialize(path) else "sandbox/.env already exists; kept unchanged")
