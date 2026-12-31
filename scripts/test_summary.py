"""Shows test results on the run page. Usage: test_summary.py <service> <junit xml files...>"""
import sys
import xml.etree.ElementTree as ET


def rows(files):
    for file in files:
        for case in ET.parse(file).getroot().iter("testcase"):
            bad = case.find("failure") is not None or case.find("error") is not None
            result = "❌ failed" if bad else "skipped" if case.find("skipped") is not None else "✅ passed"
            yield case.get("name", "?").replace("|", "/"), result, float(case.get("time") or 0)


if __name__ == "__main__":
    print(f"### {sys.argv[1]}\n\n| Test | Result | Seconds |\n|---|---|---|")
    for name, result, seconds in rows(sys.argv[2:]):
        print(f"| {name} | {result} | {seconds:.2f} |")
