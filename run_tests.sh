#!/usr/bin/env bash
# Run pytest and produce a JSON report from the junit XML
pytest --junitxml=report.xml -q
python - <<'PY'
import xml.etree.ElementTree as ET
import json
import sys
try:
    tree = ET.parse('report.xml')
    root = tree.getroot()
    tests = int(root.attrib.get('tests', '0'))
    failures = int(root.attrib.get('failures', '0'))
    errors = int(root.attrib.get('errors', '0'))
    skipped = int(root.attrib.get('skipped', '0'))
    data = {
        'tests': tests,
        'failures': failures,
        'errors': errors,
        'skipped': skipped,
        'time': root.attrib.get('time', '0'),
    }
    with open('test_report_template.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    print('Wrote test_report_template.json')
except Exception as e:
    print('Failed to parse junit xml:', e)
    sys.exit(2)
PY
