"""Run applicant-authored checks through the public CLI."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
LABELS = {"supported", "unsupported"}


def main():
    try:
        cases = json.loads((ROOT / "examples.json").read_text(encoding="utf-8"))
        if not isinstance(cases, dict):
            raise ValueError("expected a JSON object")
    except (OSError, ValueError) as error:
        print("examples.json:", ascii(str(error)), file=sys.stderr)
        return 2
    failed = False
    for name in ("supported", "unsupported", "mixed"):
        case = cases.get(name, {})
        if not isinstance(case, dict):
            print(name, "must be an object", file=sys.stderr)
            failed = True
            continue
        ref, answer, expected = (case.get(k) for k in ("reference", "answer", "expected"))
        required = LABELS if name == "mixed" else {name}
        if not (all(isinstance(s, str) and s.strip() for s in (ref, answer))
                and isinstance(expected, list) and all(isinstance(v, str) for v in expected)
                and set(expected) == required):
            print(name, "incomplete or invalid")
            failed = True
            continue
        run = subprocess.run([sys.executable, str(ROOT / "check.py"), "--", ref, answer],
                             capture_output=True, encoding="utf-8")
        if run.returncode:
            print(name, run.stderr.strip())
            failed = True
            continue
        rows = json.loads(run.stdout)
        if [row["verdict"] for row in rows] != expected:
            print(name, "expected", expected, "received", json.dumps(rows))
            failed = True
        else:
            print(name, "passed")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
