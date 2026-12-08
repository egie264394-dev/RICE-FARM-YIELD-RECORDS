
import subprocess
import sys
import unittest
from pathlib import Path


class PytestSuiteCompatibilityTest(unittest.TestCase):
    """Run the existing pytest suite through unittest discovery."""

    def test_complete_pytest_suite(self):
        project_root = Path(__file__).resolve().parent.parent

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "-v",
                "tests/test_api.py",
                "tests/test_app.py",
            ],
            cwd=project_root,
            capture_output=True,
            text=True,
        )

        print(result.stdout)

        if result.stderr:
            print(result.stderr)

        self.assertEqual(
            result.returncode,
            0,
            "The existing pytest suite reported failures."
        )


if __name__ == "__main__":
    unittest.main()
