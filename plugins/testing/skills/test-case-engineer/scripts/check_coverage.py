#!/usr/bin/env python3
"""诊断用例文件是否完整解析。仅输出计数和文件名，不打印用例正文。

用法：python scripts/check_coverage.py <用例目录或文件> [--show 12]
退出码：0 全部解析；1 存在漏检或未发现用例。
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from validate_cases import collect_targets, parse_file  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="用例解析覆盖率诊断")
    ap.add_argument("target")
    ap.add_argument("--show", type=int, default=12, help="最多列出多少个解析不完整的文件")
    args = ap.parse_args(argv)

    target = Path(args.target).resolve()
    files = collect_targets(target)
    explicit = target.is_file()
    incomplete = []
    total_cases = complete = 0
    for path in files:
        _, cases, issues = parse_file(path, "auto", explicit)
        total_cases += len(cases)
        if not cases or any(i.code == "FILE_FORMAT" for i in issues):
            if issues:
                incomplete.append(path)
        else:
            complete += 1

    total = complete + len(incomplete)
    print(f"扫描 {len(files)} 个文件，其中用例文件 {total} 个")
    print(f"完整解析      {complete}")
    print(f"解析不完整    {len(incomplete)}")
    print(f"识别用例总数  {total_cases}")
    if not total:
        print("未发现用例文件，无法计算解析覆盖率")
        return 1
    print(f"解析覆盖率    {complete / total:.1%}")
    for path in incomplete[:args.show]:
        print(f"  {path.name}")
    return 1 if incomplete else 0


if __name__ == "__main__":
    sys.exit(main())
