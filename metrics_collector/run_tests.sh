#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHONPATH="$PWD" pytest tests --junitxml=tests/results.xml
python - <<'PY'
import json
import time
from pathlib import Path
from xml.etree import ElementTree as ET

template_path = Path("test_report_template.json")
report_path = Path("test_report.json")
template = json.loads(template_path.read_text(encoding="utf-8"))
tree = ET.parse("tests/results.xml")
root = tree.getroot()
summary = template.get("summary", {})
summary.update(
    {
        "tests_run": int(root.attrib.get("tests", 0)),
        "failures": int(root.attrib.get("failures", 0)),
        "errors": int(root.attrib.get("errors", 0)),
        "skipped": int(root.attrib.get("skipped", 0)),
        "timestamp": int(time.time()),
    }
)
tests = []
for case in root.findall(".//testcase"):
    status = "passed"
    if case.find("failure") is not None:
        status = "failed"
    elif case.find("error") is not None:
        status = "error"
    elif case.find("skipped") is not None:
        status = "skipped"
    tests.append(
        {
            "name": f\"{case.get('classname')}.{case.get('name')}\",
            "duration": float(case.get("time", 0.0)),
            "status": status,
        }
    )
template["summary"] = summary
template["tests"] = tests
report_path.write_text(json.dumps(template, indent=2), encoding="utf-8")
PY
