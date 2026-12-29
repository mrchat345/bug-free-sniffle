import os
from pathlib import Path
import tempfile
import unittest

from sandbox.init_env import initialize


class SandboxCredentialsTests(unittest.TestCase):
    def test_create_and_preserve(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".env"
            self.assertTrue(initialize(path))
            before = path.read_text()
            self.assertFalse(initialize(path))
            self.assertEqual(path.read_text(), before)
            fields = dict(line.split("=", 1) for line in before.splitlines() if "=" in line)
            self.assertEqual(len(fields["SANDBOX_API_KEY_SECRET"]), 64)
            self.assertGreaterEqual(len(fields["SANDBOX_INITIAL_PASSWORD"]), 24)
            self.assertNotEqual(fields["SANDBOX_API_KEY_SECRET"], fields["SANDBOX_JWT_SECRET"])
            if os.name == "posix":
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_independent_sandboxes(self):
        with tempfile.TemporaryDirectory() as directory:
            a, b = Path(directory) / "a", Path(directory) / "b"
            self.assertTrue(initialize(a))
            self.assertTrue(initialize(b))
            self.assertNotEqual(a.read_text(), b.read_text())
