import json
import os
from datetime import datetime, timezone


def main() -> None:
    results_file = os.environ.get("RESULTS_FILE", "results.json")
    report_file = os.environ.get("REPORT_FILE", "ci-report.json")

    with open(results_file, "r", encoding="utf-8") as f:
        raw = json.load(f)

    report = {
        "student_name": "M. Sheraz Ijaz",
        "registration_no": "FA23-BSE-065",
        "job_name": os.environ.get("JOB_NAME", "fa23-bse-065-assignment-pipeline"),
        "build_number": os.environ.get("BUILD_NUMBER", "local"),
        "agent_name": os.environ.get("NODE_NAME", "local"),
        "git_commit": os.environ.get("GIT_COMMIT", "unknown"),
        "git_branch": os.environ.get("GIT_BRANCH", "main"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total": raw.get("total", 0),
        "passed": raw.get("passed", 0),
        "failed": raw.get("failed", 0),
        "status": raw.get("status", "UNKNOWN"),
        "tests": raw.get("tests", []),
    }

    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Generated {report_file}: status={report['status']}, passed={report['passed']}, failed={report['failed']}")


if __name__ == "__main__":
    main()
