import copy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from scripts.diagnostic_report import report
from scripts.validate_benchmark import validate


class CommunityTests(unittest.TestCase):
    def setUp(self):
        self.example = json.loads(Path("benchmarks/results/example.json").read_text(encoding="utf-8"))

    def test_example(self):
        self.assertEqual(validate(self.example), [])

    def test_reject_duplicate_and_missing(self):
        data = copy.deepcopy(self.example)
        data["tasks"][0]["id"] = 2
        self.assertTrue(validate(data))

    def test_reject_invalid_duration(self):
        for value in (-1, True, float("nan")):
            data = copy.deepcopy(self.example)
            data["tasks"][0]["human_seconds"] = value
            self.assertTrue(validate(data))

    def test_reject_unknown_fields(self):
        self.example["token"] = "synthetic"
        self.assertTrue(validate(self.example))

    @patch("scripts.diagnostic_report.shutil.which", return_value="/private/example")
    def test_diagnostic_omits_paths(self, _which):
        result = json.dumps(report())
        self.assertNotIn("/private", result)
        self.assertEqual(set(report()), {"format_version", "os_family", "python", "commands_on_path"})


if __name__ == "__main__":
    unittest.main()
