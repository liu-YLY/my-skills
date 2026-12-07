"""Report skill default-path context size by mode.

Usage:
    python scripts/skill-context-report.py
    python scripts/skill-context-report.py --skill test-case-engineer --json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from skill_context import load_config, measure_all, measure_mode


def print_table(report: dict) -> None:
    print("| Skill / Mode | 字符 | 行数 | Token(估) | 当前门槛 | CI 目标 | 距 CI 目标 |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    total_markdown = 0
    methods = set()
    for skill, data in report["skills"].items():
        total_markdown += data["total_markdown_characters"]
        entry = data.get("entry")
        if entry:
            methods.add(entry["token_method"])
            budget = entry["budget"]
            target = entry["target"]
            print(
                f"| {skill} / entry | {entry['characters']:,} | {entry['lines']:,} | "
                f"{entry['tokens']:,} | {budget:,} | {target:,} | {target - entry['characters']:+,} |"
            )
        for name, mode in data["modes"].items():
            methods.add(mode["token_method"])
            budget = mode["budget"] or 0
            target = mode["target"] or 0
            print(
                f"| {skill} / {name} | {mode['characters']:,} | {mode['lines']:,} | "
                f"{mode['tokens']:,} | {budget:,} | {target:,} | {target - mode['characters']:+,} |"
            )
    print()
    print(f"目录内全部 Markdown：{total_markdown:,} 字符")
    print(f"Token 口径：{', '.join(sorted(methods))}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--skill")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    config = load_config(args.config) if args.config else load_config()
    report = measure_all(args.root, config, args.skill)
    for skill, data in report["skills"].items():
        entry = config["skills"][skill].get("entry")
        if entry:
            measured = measure_mode(args.root, skill, {**entry, "files": [entry["file"]]})
            measured["mode"] = "entry"
            data["entry"] = measured
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_table(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
