"""
run_tests.py

Run pytest programmatically and emit a JSON test report using an embedded plugin.
"""

from __future__ import annotations

import json
import sys
from typing import Any

import pytest


class _CollectorPlugin:
    def __init__(self):
        self.results = {"collected": 0, "passed": 0, "failed": 0, "skipped": 0}

    def pytest_collection_modifyitems(self, session, config, items):
        self.results["collected"] = len(items)

    def pytest_runtest_logreport(self, report):
        if report.when == "call":
            if report.outcome == "passed":
                self.results["passed"] += 1
            elif report.outcome == "failed":
                self.results["failed"] += 1
            elif report.outcome == "skipped":
                self.results["skipped"] += 1


def main(argv=None):
    plugin = _CollectorPlugin()
    rc = pytest.main(["-q"], plugins=[plugin])
    report = {"return_code": rc, **plugin.results}
    with open("test_report_template.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("Wrote test_report_template.json:")
    print(json.dumps(report, indent=2))
    return rc


if __name__ == "__main__":
    sys.exit(main())
