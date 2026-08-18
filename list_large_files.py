
import argparse
import json
import os
import sys


def load_nas_list(config_path):
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def scan_nas(name, root_path, threshold_bytes):
    """Recursively walk root_path, yielding (name, full_path, size_bytes) for large files."""
    if not os.path.isdir(root_path):
        print(f"[{name}] NOT REACHABLE: {root_path}", file=sys.stderr)
        return

    for dirpath, _dirnames, filenames in os.walk(root_path):
        for filename in filenames:
            full_path = os.path.join(dirpath, filename)
            try:
                size_bytes = os.path.getsize(full_path)
            except OSError as e:
                print(f"[{name}] skip (stat failed): {full_path} ({e})", file=sys.stderr)
                continue
            if size_bytes > threshold_bytes:
                yield name, full_path, size_bytes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("threshold_gb", type=float, nargs="?", default=100.0)
    parser.add_argument(
        "--config",
        default=os.path.join(os.path.dirname(__file__), "nas_paths.json"),
    )
    parser.add_argument(
        "--out",
        default=os.path.join(os.path.dirname(__file__), "large_files_report.txt"),
    )
    args = parser.parse_args()

    threshold_bytes = args.threshold_gb * 1024**3
    nas_list = load_nas_list(args.config)

    results = []
    for entry in nas_list:
        results.extend(scan_nas(entry["name"], entry["path"], threshold_bytes))

    results.sort(key=lambda r: r[2], reverse=True)

    lines = []
    lines.append(f"Threshold: {args.threshold_gb} GB")
    lines.append(f"NAS storages scanned: {len(nas_list)}")
    lines.append(f"Found {len(results)} file(s) over threshold:\n")
    for name, full_path, size_bytes in results:
        lines.append(f"{size_bytes / 1024**3:8.2f} GB  [{name}]  {full_path}")

    report = "\n".join(lines)
    print(report)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print(f"\nSaved to {args.out}")


if __name__ == "__main__":
    main()
