import argparse
import json
import os


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--metrics", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()

    info = load(os.path.join(a.metrics, "model-info.json"))
    lat = load(os.path.join(a.metrics, "latency.json")).get("client_ms", {})
    ver = load(os.path.join(a.metrics, "verify.json"))

    summary = {
        "commit": os.getenv("GITHUB_SHA", "")[:7],
        "event": os.getenv("GITHUB_EVENT_NAME", ""),
        "epochs": os.getenv("EPOCHS", ""),
        "accuracy": info.get("accuracy"),
        "model_size_kb": info.get("model_size_kb"),
        "latency_ms": lat,
        "golden_samples": {"passed": ver.get("passed"), "total": ver.get("total")},
    }
    with open(os.path.join(a.metrics, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    g = summary["golden_samples"]
    md = (
        "## ML pipeline report\n\n"
        "| Параметр | Значення |\n|---|---|\n"
        f"| Commit | {summary['commit']} |\n"
        f"| Подія | {summary['event']} |\n"
        f"| Епох | {summary['epochs']} |\n"
        f"| Accuracy, % | {summary['accuracy']} |\n"
        f"| Розмір моделі, КБ | {summary['model_size_kb']} |\n"
        f"| Latency mean / p50 / p95, мс | {lat.get('mean')} / {lat.get('p50')} / {lat.get('p95')} |\n"
        f"| Еталонні зразки | {g['passed']} / {g['total']} |\n"
    )
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(md)


if __name__ == "__main__":
    main()