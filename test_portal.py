import json
import os
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone

from portal import app, init_db


class AssignmentPortalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp_dir.name, "test_submissions.db")
        app.config["TESTING"] = True
        app.config["DATABASE"] = self.db_path
        init_db(self.db_path)
        self.client = app.test_client()

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def _count_rows(self) -> int:
        conn = sqlite3.connect(self.db_path)
        try:
            return conn.execute("SELECT COUNT(*) FROM submissions").fetchone()[0]
        finally:
            conn.close()

    def test_valid_submission_saved(self) -> None:
        """Complete details and valid submission URL should be saved successfully."""
        resp = self.client.post(
            "/submit",
            data={
                "student_name": "M. Sheraz Ijaz",
                "reg_no": "FA23-BSE-065",
                "assignment_title": "CSC418 Assignment 3",
                "submission_url": "https://github.com/sherazijaz5041-glitch/devopsassignment3-065",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"FA23-BSE-065", resp.data)
        self.assertIn(b"CSC418 Assignment 3", resp.data)
        self.assertEqual(self._count_rows(), 1)

    def test_missing_registration_number_rejected(self) -> None:
        """Missing registration number should be rejected and not saved."""
        resp = self.client.post(
            "/submit",
            data={
                "student_name": "M. Sheraz Ijaz",
                "reg_no": "",
                "assignment_title": "CSC418 Assignment 3",
                "submission_url": "https://github.com/sherazijaz5041-glitch/devopsassignment3-065",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn(b"Registration number is required.", resp.data)
        self.assertEqual(self._count_rows(), 0)

    def test_invalid_submission_url_rejected(self) -> None:
        """Invalid submission URL should be rejected and not saved."""
        resp = self.client.post(
            "/submit",
            data={
                "student_name": "M. Sheraz Ijaz",
                "reg_no": "FA23-BSE-065",
                "assignment_title": "CSC418 Assignment 3",
                "submission_url": "not-a-valid-url",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 400)
        self.assertIn(b"valid http:// or https:// URL", resp.data)
        self.assertEqual(self._count_rows(), 0)


def run_and_save_results(output_path: str = "results.json") -> int:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(AssignmentPortalTests)
    result = unittest.TestResult()

    executed_tests = []

    class TrackingResult(unittest.TextTestResult):
        def addSuccess(self, test):
            super().addSuccess(test)
            executed_tests.append({"name": test._testMethodName, "status": "PASSED", "message": ""})

        def addFailure(self, test, err):
            super().addFailure(test, err)
            executed_tests.append(
                {"name": test._testMethodName, "status": "FAILED", "message": str(err[1])}
            )

        def addError(self, test, err):
            super().addError(test, err)
            executed_tests.append(
                {"name": test._testMethodName, "status": "ERROR", "message": str(err[1])}
            )

    runner = unittest.TextTestRunner(verbosity=2, resultclass=TrackingResult)
    run_result = runner.run(suite)

    total = run_result.testsRun
    failed = len(run_result.failures) + len(run_result.errors)
    passed = total - failed

    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total": total,
        "passed": passed,
        "failed": failed,
        "status": "PASSED" if failed == 0 else "FAILED",
        "tests": executed_tests,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"Saved test results to {output_path}: total={total}, passed={passed}, failed={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(run_and_save_results(os.environ.get("RESULTS_FILE", "results.json")))
