import pathlib
import sys
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from loregraph.acceptance_runner import SCRIPTS, check_environment, command_for, script_path


class AcceptanceRunnerTests(unittest.TestCase):
    def test_scripts_exist(self):
        missing = [name for name in SCRIPTS if not script_path(name).is_file()]
        self.assertEqual(missing, [])

    def test_command_for_powershell_and_python(self):
        ps = command_for(Path("tests/pg/P2-01_export.ps1"))
        self.assertEqual(ps[:2], ["powershell", "-NoProfile"])
        py = command_for(Path("tests/pg/P2-03_api_concurrency.py"))
        self.assertEqual(Path(py[1]), Path("tests/pg/P2-03_api_concurrency.py"))

    def test_check_environment_reports_missing_password(self):
        missing = check_environment({})
        self.assertIn("PGPASSWORD", missing)

    def test_check_environment_ok_with_password(self):
        missing = check_environment({"PGPASSWORD": "x"})
        self.assertNotIn("PGPASSWORD", missing)


if __name__ == "__main__":
    unittest.main()
