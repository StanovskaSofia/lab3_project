import argparse
import json
import os
import sys

import requests


def get_label(data):
    for k in ("label", "class", "prediction", "predicted_class"):
        if k in data:
            return str(data[k])
    raise KeyError(f"no label key in {data}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url", required=True)
    p.add_argument("--expected", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()

    with open(a.expected, encoding="utf-8") as f:
        expected = json.load(f)
    base = os.path.dirname(a.expected)

    passed, details = 0, {}
    for name, exp in expected.items():
        try:
            with open(os.path.join(base, name), "rb") as f:
                r = requests.post(
                    f"{a.url}/predict",
                    files={"file": (name, f, "audio/wav")},  
                    timeout=30,
                )
            r.raise_for_status()
            got = get_label(r.json())
        except (requests.RequestException, KeyError, ValueError) as e:
            got = f"ERROR: {e}"
        ok = got == exp
        passed += ok
        details[name] = {"expected": exp, "got": got, "ok": ok}
        print(name, exp, got, "OK" if ok else "FAIL")

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"passed": passed, "total": len(expected), "details": details}, f, indent=2)
    sys.exit(0 if passed == len(expected) else 1)


if __name__ == "__main__":
    main()