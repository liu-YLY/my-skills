"""Validate cases, run Codex experiments and summarize paired results."""

import argparse
import hashlib
import math
import os
import random
import re
import shutil
import statistics
import subprocess
import tempfile
import time
import uuid
import json
from collections import Counter
from pathlib import Path


RESULT_VARIANTS = {"with_skill", "baseline", "old", "new", "no_skill"}
TRIGGER_CATEGORIES = {"positive", "negative", "near_miss", "skill_conflict"}


def read_cases(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    groups = [("task", data)] if isinstance(data, list) else [
        ("task", data.get("evals", data.get("prompts", data.get("task_cases", [])))),
        ("trigger", data.get("trigger_evals", [dict(row["original"], id=row["id"], skill=row["skill"])
                                               for row in data.get("original_trigger_cases", [])])),
    ]
    cases = []
    seen = set()
    for kind, rows in groups:
        for index, row in enumerate(rows, 1):
            case_id = str(row.get("id", index))
            prompt = row.get("prompt", row.get("query", ""))
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError(f"{path}: {case_id} has no prompt")
            key = (kind, case_id)
            if key in seen:
                raise ValueError(f"{path}: duplicate {key}")
            seen.add(key)
            checks = row.get("expectations", row.get("validation_points", row.get("checks", [])))
            expected = row.get("expected", row.get("expected_behavior"))
            if not isinstance(checks, list) or not all(isinstance(v, str) for v in checks):
                raise ValueError(f"{path}: {case_id} has invalid expectations")
            if expected:
                if not isinstance(expected, str):
                    raise ValueError(f"{path}: {case_id} has invalid expected text")
                checks = [expected, *checks]
            if kind == "task" and not checks:
                raise ValueError(f"{path}: {case_id} has no expectations")
            if kind == "trigger" and not isinstance(row.get("should_trigger"), bool):
                raise ValueError(f"{path}: {case_id} has no trigger label")
            cases.append(dict(skill=row.get("skill", path.parent.name), id=case_id, kind=kind,
                              prompt=prompt, checks=checks,
                              should_trigger=row.get("should_trigger"),
                              category=row.get("category")))
    return cases


def validate_trigger_coverage(cases: list[dict]) -> None:
    """Require routing coverage for every skill represented by task cases."""
    skills = {case["skill"] for case in cases if case["kind"] == "task"}
    for skill in sorted(skills):
        triggers = [case for case in cases
                    if case["skill"] == skill and case["kind"] == "trigger"]
        categories = {case["category"] for case in triggers}
        missing = sorted(TRIGGER_CATEGORIES - categories)
        if missing:
            raise ValueError(f"{skill}: missing trigger categories {missing}")
        if not any(case["should_trigger"] for case in triggers):
            raise ValueError(f"{skill}: trigger suite has no positive label")
        if not any(not case["should_trigger"] for case in triggers):
            raise ValueError(f"{skill}: trigger suite has no negative label")


def read_results(path: Path, cases: list[dict]) -> list[dict]:
    """Validate JSONL model results against normalized evaluation cases."""
    case_map = {(case["skill"], case["id"], case["kind"]): case for case in cases}
    results = []
    seen = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as error:
            raise ValueError(f"{path}:{line_number}: invalid JSON: {error.msg}") from error
        key = (str(row.get("skill", "")), str(row.get("id", "")), row.get("kind"))
        if key not in case_map:
            raise ValueError(f"{path}:{line_number}: unknown evaluation case {key}")
        variant = row.get("variant")
        run = row.get("run")
        result_key = (*key, variant, run)
        if variant not in RESULT_VARIANTS:
            raise ValueError(f"{path}:{line_number}: invalid variant {variant!r}")
        if not isinstance(run, int) or isinstance(run, bool) or run < 1:
            raise ValueError(f"{path}:{line_number}: run must be a positive integer")
        if result_key in seen:
            raise ValueError(f"{path}:{line_number}: duplicate result {result_key}")
        seen.add(result_key)
        duration = row.get("duration_seconds")
        output_chars = row.get("output_characters")
        output_path = row.get("output_path")
        if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration < 0:
            raise ValueError(f"{path}:{line_number}: invalid duration_seconds")
        if not isinstance(output_chars, int) or isinstance(output_chars, bool) or output_chars < 0:
            raise ValueError(f"{path}:{line_number}: invalid output_characters")
        if not isinstance(output_path, str) or not output_path.strip():
            raise ValueError(f"{path}:{line_number}: output_path must be a non-empty string")
        errors = []
        if not math.isfinite(duration):
            errors.append("duration_seconds is not finite")
        output = Path(output_path)
        if not output.is_absolute():
            output = path.parent / output
        try:
            content = output.read_bytes()
            if len(content.decode("utf-8")) != output_chars:
                errors.append("output_characters does not match artifact")
            actual_hash = hashlib.sha256(content).hexdigest()
            if row.get("output_sha256", actual_hash) != actual_hash:
                errors.append("output_sha256 does not match artifact")
        except (OSError, UnicodeError) as error:
            errors.append(f"output artifact unavailable: {error}")
        row["evidence_errors"] = errors
        row["artifact_verified"] = not errors
        case = case_map[key]
        if key[2] == "task":
            checks = row.get("check_results")
            if (not isinstance(checks, list) or
                    len(checks) != len(case["checks"]) or
                    not all(isinstance(value, bool) for value in checks)):
                raise ValueError(
                    f"{path}:{line_number}: check_results must contain "
                    f"{len(case['checks'])} booleans"
                )
        else:
            if not isinstance(row.get("predicted_trigger"), bool):
                raise ValueError(f"{path}:{line_number}: predicted_trigger must be boolean")
        results.append(row)
    return results


def summarize_results(results: list[dict], cases: list[dict], expected_runs: int = 1,
                      variants: list[str] | None = None, expected_trigger_runs: int | None = None) -> dict:
    """Produce deterministic task and trigger metrics grouped by variant."""
    if isinstance(expected_runs, bool) or not isinstance(expected_runs, int) or expected_runs < 1:
        raise ValueError("expected_runs must be a positive integer")
    if expected_trigger_runs is not None and (isinstance(expected_trigger_runs, bool)
            or not isinstance(expected_trigger_runs, int) or expected_trigger_runs < 1):
        raise ValueError("expected_trigger_runs must be a positive integer")
    repeats = {"task": expected_runs, "trigger": expected_trigger_runs or expected_runs}
    variants = variants or (["old", "new", "no_skill"] if any(
        row["variant"] in {"old", "new", "no_skill"} for row in results) else ["with_skill", "baseline"])
    if len(set(variants)) != len(variants) or not set(variants) <= RESULT_VARIANTS:
        raise ValueError("invalid or duplicate variants")
    case_map = {(case["skill"], case["id"], case["kind"]): case for case in cases}
    expected_keys = set(case_map)
    expected_run_keys = {(*key, run) for key in expected_keys for run in range(1, repeats[key[2]] + 1)}
    def run_key(row):
        return (str(row["skill"]), str(row["id"]), row["kind"], row["run"])
    valid_keys = {variant: {run_key(row) for row in results if row["variant"] == variant
                           and row.get("artifact_verified", False)} & expected_run_keys
                  for variant in variants}
    paired_keys = expected_run_keys.intersection(*(valid_keys[variant] for variant in variants))
    def labels(keys):
        return [f"{skill}:{kind}:{case_id}:run-{run}" for skill, case_id, kind, run in sorted(keys)]
    summaries = {}
    for variant in sorted(variants):
        invalid_rows = [row for row in results if row["variant"] == variant
                        and not row.get("artifact_verified", False)]
        rows = [row for row in results if row["variant"] == variant
                and row.get("artifact_verified", False)]
        metric_rows = [row for row in rows if run_key(row) in paired_keys]
        task_rows = [row for row in metric_rows if row["kind"] == "task"]
        trigger_rows = [row for row in metric_rows if row["kind"] == "trigger"]
        check_values = [value for row in task_rows for value in row["check_results"]]
        completed_keys = {key for key in expected_keys if all(
            (*key, run) in valid_keys[variant] for run in range(1, repeats[key[2]] + 1))}
        missing_keys = sorted(expected_keys - completed_keys)
        confusion = Counter()
        for row in trigger_rows:
            case = case_map[(row["skill"], str(row["id"]), "trigger")]
            expected = case["should_trigger"]
            predicted = row["predicted_trigger"]
            confusion[(expected, predicted)] += 1
        tp = confusion[(True, True)]
        fp = confusion[(False, True)]
        fn = confusion[(True, False)]
        precision = tp / (tp + fp) if tp + fp else None
        recall = tp / (tp + fn) if tp + fn else None
        expected_count = len(expected_keys)
        completed_count = len(completed_keys)
        summaries[variant] = {
            "runs": len(valid_keys[variant]),
            "expected_runs": len(expected_run_keys),
            "repetitions_per_case": expected_runs if repeats["task"] == repeats["trigger"] else None,
            "repetitions_per_kind": repeats,
            "completed_runs": len(valid_keys[variant]),
            "run_completion_rate": len(valid_keys[variant]) / len(expected_run_keys) if expected_run_keys else None,
            "missing_runs": labels(expected_run_keys - valid_keys[variant]),
            "unpaired_runs": labels(valid_keys[variant] - paired_keys),
            "unexpected_runs": labels({run_key(row) for row in rows} - expected_run_keys),
            "invalid_runs": [{"id": row["id"], "kind": row["kind"], "run": row["run"],
                              "errors": row.get("evidence_errors", ["artifact not verified"])}
                             for row in invalid_rows],
            "expected_cases": expected_count,
            "completed_cases": completed_count,
            "completion_rate": completed_count / expected_count if expected_count else None,
            "missing_cases": [f"{skill}:{kind}:{case_id}"
                              for skill, case_id, kind in missing_keys],
            "task_runs": len(task_rows),
            "checks_passed": sum(check_values),
            "checks_total": len(check_values),
            "trigger_runs": len(trigger_rows),
            "trigger_confusion": {
                "true_positive": tp,
                "false_positive": fp,
                "true_negative": confusion[(False, False)],
                "false_negative": fn,
            },
            "trigger_precision": precision,
            "trigger_recall": recall,
            "mean_duration_seconds": (
                sum(row["duration_seconds"] for row in metric_rows) / len(metric_rows) if metric_rows else None
            ),
            "mean_output_characters": (
                sum(row["output_characters"] for row in metric_rows) / len(metric_rows) if metric_rows else None
            ),
        }
    status = "evaluated" if all(
        summary["run_completion_rate"] == 1.0 and not summary["invalid_runs"]
        and not summary["unexpected_runs"] for summary in summaries.values()
    ) else "partial"
    return {"status": status, "variants": summaries}


def load_cases(root: Path, skill: str | None = None) -> list[dict]:
    cases = []
    paths = sorted(root.glob("plugins/*/skills/*/test-prompts.json"))
    regressions = root / "docs/skill-evaluation/business-regressions.json"
    if regressions.exists():
        paths.append(regressions)
    for path in paths:
        cases.extend(case for case in read_cases(path)
                     if skill is None or skill == case["skill"])
    return cases


def codex_attempt(out, source, skill, model, prompt, timeout, with_peers=False):
    output = out.resolve() / f"{uuid.uuid4().hex}.txt"
    home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    roots = [Path.home() / ".agents/skills", home / "skills"]
    paths = [p for root in roots for p in sorted(root.glob("*/SKILL.md"))
             if not with_peers or p.parent.name == skill]
    disabled = ",".join(f"{{path={json.dumps(str(p))},enabled=false}}" for p in paths)
    cmd = ["codex", "exec", "--ephemeral", "--json", "--skip-git-repo-check", "--ignore-user-config",
           "--disable", "apps", "--disable", "plugins", "--disable", "skill_search",
           "--sandbox", "read-only", "-m", model,
           "-c", f"skills.config=[{disabled}]", "-o", str(output), "-"]
    with tempfile.TemporaryDirectory() as folder:
        local = Path(folder).resolve() / ".agents/skills" / skill
        if source:
            shutil.copytree(source, local)
        start = time.monotonic()
        try:
            proc = subprocess.run(cmd, cwd=folder, input=prompt, capture_output=True, text=True, timeout=timeout)
            events = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
            error = f"exit {proc.returncode}" if proc.returncode else None
        except subprocess.TimeoutExpired:
            events, error = [], "timeout"
        elapsed = time.monotonic() - start
    completed = next((e for e in events if e["type"] == "turn.completed"), None)
    if not completed or not output.exists() or not output.stat().st_size:
        error = error or "incomplete turn"
    data = output.read_bytes() if output.exists() else b""
    items = [e["item"] for e in events if e["type"] == "item.completed"]
    tools = [i for i in items if i["type"] in {"command_execution", "mcp_tool_call", "web_search",
                                               "dynamic_tool_call", "collab_tool_call"}]
    mentions = []
    for item in tools:
        for prefix, name in re.findall(rf"([\w.~$/-]*/){re.escape(skill)}/([\w./-]+)", item.get("command", "")):
            path = Path(prefix) / skill
            if not source or path not in (local, Path(".agents/skills") / skill):
                error = error or "unexpected target skill path"
            mentions.append(dict(file=name, exit_code=item.get("exit_code")))
    return dict(output_path=output.name, output_sha256=hashlib.sha256(data).hexdigest(),
                output_characters=len(data.decode()), duration_seconds=elapsed, error=error,
                usage=completed.get("usage") if completed else None,
                tool_calls=len(tools) if error != "timeout" else None, skill_path_mentions=mentions)


def run_codex(args, cases, parser):
    if not args.model or not args.skill or not args.ids or args.timeout <= 0:
        parser.error("--run-codex requires --model, --skill, --ids and a positive timeout")
    if args.prices and not all(math.isfinite(v) and v >= 0 for v in args.prices):
        parser.error("prices must be finite and non-negative")
    if not re.fullmatch(r"[a-z0-9-]+", args.skill):
        parser.error("invalid skill name")
    cases = [c for c in cases if c["kind"] == args.kind and c["id"] in args.ids]
    if {c["id"] for c in cases} != set(args.ids):
        parser.error("unknown case ID for the selected skill and kind")
    current = args.new_skill or next(args.root.glob(f"plugins/*/skills/{args.skill}"), None)
    sources = {"new": current}
    if args.old_skill:
        sources["old"] = args.old_skill
    if args.kind == "task":
        sources["no_skill"] = None
    if args.variants:
        if len(set(args.variants)) != len(args.variants) or not set(args.variants) <= sources.keys():
            parser.error("choose distinct new, old (requires --old-skill), or no_skill (task only)")
        sources = {v: sources[v] for v in args.variants}
    out = args.run_codex
    hashes = {}
    for variant, source in sources.items():
        if variant == "no_skill":
            continue
        if not source or not (source / "SKILL.md").is_file() or out.resolve().is_relative_to(source.resolve()):
            parser.error(f"invalid {variant} skill directory or nested output")
        header = (source / "SKILL.md").read_text(encoding="utf-8").split("---", 2)
        if len(header) != 3 or not re.search(rf"(?m)^name: +{args.skill} *$", header[1]):
            parser.error(f"{variant} SKILL.md must declare name: {args.skill}")
    out.mkdir(mode=0o700, parents=True)
    for variant, source in sources.items():
        if source:
            snapshot = out / variant
            shutil.copytree(source, snapshot, ignore=shutil.ignore_patterns(
                "test-prompts.json", "evals", ".git", "__pycache__", ".pytest_cache", ".hypothesis"))
            index = [(str(p.relative_to(snapshot)), hashlib.sha256(p.read_bytes()).hexdigest())
                     for p in sorted(snapshot.rglob("*")) if p.is_file()]
            hashes[variant] = hashlib.sha256(json.dumps(index).encode()).hexdigest()
            sources[variant] = snapshot
    repeats = (args.expected_trigger_runs if args.kind == "trigger" else None) or args.expected_runs
    variants = list(sources)
    manifest = dict(model=args.model, cli=subprocess.run(["codex", "--version"], text=True,
                    capture_output=True, check=True).stdout.strip(), cases=cases, runs=repeats,
                    versions=hashes, variants=variants, timeout=args.timeout, prices=args.prices, with_peers=args.with_peers)
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    reviews = []
    with (out / "attempts.jsonl").open("w", encoding="utf-8") as log:
        for run in range(1, repeats + 1):
            for index, case in enumerate(cases):
                offset = (run - 1 + index) % len(variants)
                for variant in variants[offset:] + variants[:offset]:
                    row = codex_attempt(out, sources[variant], args.skill, args.model,
                                        case["prompt"], args.timeout, args.with_peers)
                    row.update(skill=args.skill, id=case["id"], kind=args.kind, variant=variant, run=run)
                    print(json.dumps(row), file=log, flush=True)
                    if not row["error"]:
                        fields = (dict(checks=case["checks"], check_results=None, business_passed=None)
                                  if args.kind == "task" else dict(predicted_trigger=None,
                                      skill_path_mentions=row["skill_path_mentions"]))
                        reviews.append(dict(output_path=row["output_path"], prompt=case["prompt"],
                                            evidence="", **fields))
    random.SystemRandom().shuffle(reviews)
    (out / "review.json").write_text(json.dumps(reviews, ensure_ascii=False, indent=2), encoding="utf-8")
    return codex_report(out)


def codex_report(out):
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    attempts = [json.loads(line) for line in (out / "attempts.jsonl").read_text(encoding="utf-8").splitlines()]
    reviews = {r["output_path"]: r for r in json.loads((out / "review.json").read_text(encoding="utf-8"))}
    graded = out / "runs.jsonl"
    with graded.open("w", encoding="utf-8") as log:
        for row in attempts:
            review = reviews.get(row["output_path"], {})
            if row["error"] or not review.get("evidence", "").strip():
                continue
            keys = ("check_results", "business_passed") if row["kind"] == "task" else ("predicted_trigger",)
            if any(review.get(k) is None for k in keys):
                continue
            if not isinstance(review[keys[-1]], bool):
                raise ValueError(f"expected boolean for {keys[-1]}")
            print(json.dumps(dict(row, evidence=review["evidence"], **{k: review[k] for k in keys})), file=log)
    cases, variants = manifest["cases"], manifest["variants"]
    results = read_results(graded, cases)
    report = summarize_results(results, cases, manifest["runs"], variants)
    prices = manifest.get("prices")
    report.update(model=manifest["model"], cli=manifest["cli"], versions=manifest["versions"],
                  prices=prices, comparisons={})
    outcomes = {}
    for variant, summary in report["variants"].items():
        rows = [r for r in attempts if r["variant"] == variant]
        times = sorted(r["duration_seconds"] for r in rows)
        usage = [r["usage"] or {} for r in rows]
        totals = {k: sum(u[k] for u in usage) if usage and all(k in u for u in usage) else None
                  for k in ("input_tokens", "cached_input_tokens", "output_tokens")}
        summary.update(attempts=len(rows), errors=Counter(r["error"] for r in rows if r["error"]),
                       usage=totals, median_seconds=statistics.median(times) if times else None,
                       p95_seconds=times[math.ceil(.95 * len(times)) - 1] if len(times) >= 20 else None,
                       tool_calls=sum(r["tool_calls"] for r in rows) if all(r["tool_calls"] is not None for r in rows) else None)
        if prices and None not in totals.values():
            cached = totals["cached_input_tokens"]
            normal = totals["input_tokens"] - cached
            summary["estimated_cost"] = (normal * prices[0] + cached * prices[1]
                                         + totals["output_tokens"] * prices[2]) / 1_000_000
        if report["status"] != "evaluated" or cases[0]["kind"] != "task":
            continue
        scores = {(r["id"], r["run"]): r["business_passed"] for r in results if r["variant"] == variant}
        outcomes[variant] = scores
        passed = sum(scores.values())
        tokens = (totals["input_tokens"], totals["output_tokens"])
        summary.update(business_passed=passed, business_pass_rate=passed / len(rows),
                       all_runs_passed=sum(all(scores[c["id"], i] for i in range(1, manifest["runs"] + 1))
                                           for c in cases),
                       tokens_per_success=sum(tokens) / passed if passed and None not in tokens else None)
        if "estimated_cost" in summary:
            summary["cost_per_success"] = summary["estimated_cost"] / passed if passed else None
    if "new" in outcomes:
        for other, scores in outcomes.items():
            if other == "new":
                continue
            changes = {"gains": [], "regressions": []}
            for (case_id, run), passed in scores.items():
                if outcomes["new"][case_id, run] != passed:
                    changes["regressions" if passed else "gains"].append(f"{case_id}:{run}")
            report["comparisons"][f"new_vs_{other}"] = changes
    write_comparison(out, report)
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def write_comparison(out, report):
    lines = [f"# Codex · {report['model']} · {report['status']}", "",
             "缺少用量或尚未完成评审的指标显示为 —。耗时和用量包含失败尝试。", "",
             "| 版本 | 尝试 | 执行失败 | 耗时中位数（秒） | 输入 | 其中缓存 | 输出 | 工具调用 | 业务通过 | 每成功一次 token |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for version, stats in report["variants"].items():
        usage = stats["usage"]
        values = [version, stats["attempts"], sum(stats["errors"].values()), stats["median_seconds"],
                  usage["input_tokens"], usage["cached_input_tokens"], usage["output_tokens"],
                  stats["tool_calls"], stats.get("business_passed"), stats.get("tokens_per_success")]
        lines.append("| " + " | ".join("—" if v is None else str(round(v, 2)) if isinstance(v, float)
                                       else str(v) for v in values) + " |")
    if any(s["trigger_runs"] for s in report["variants"].values()):
        lines.extend(["", "## 触发结果", "", "| 版本 | 正确触发 | 误触发 | 正确跳过 | 漏触发 |",
                      "| --- | ---: | ---: | ---: | ---: |"])
        for version, stats in report["variants"].items():
            counts = stats["trigger_confusion"]
            lines.append(f"| {version} | {counts['true_positive']} | {counts['false_positive']} "
                         f"| {counts['true_negative']} | {counts['false_negative']} |")
    for pair, changes in report["comparisons"].items():
        lines.extend(["", f"## {pair}", "", "按题号和轮次列出业务结果变化。", "",
                      "- 新增通过 " + (", ".join(changes["gains"]) or "无"),
                      "- 新增失败 " + (", ".join(changes["regressions"]) or "无")])
    (out / "comparison.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--skill")
    parser.add_argument("--cases-file", type=Path, help="Use an explicitly frozen selected suite")
    parser.add_argument("--expected-runs", type=int, default=1, help="Required repeats per case; formal evaluation uses 3")
    parser.add_argument("--expected-trigger-runs", type=int, help="Trigger repeats; defaults to --expected-runs")
    parser.add_argument("--variants", nargs="+", choices=sorted(RESULT_VARIANTS))
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--json", action="store_true", help="Emit normalized cases for a model runner")
    action.add_argument("--run-codex", type=Path, metavar="DIR", help="Run selected prompts via Codex in a fresh directory")
    action.add_argument("--report", type=Path, metavar="DIR", help="Rebuild a Codex report after independent review")
    parser.add_argument("--ids", nargs="+", help="Case IDs to run")
    parser.add_argument("--kind", choices=["task", "trigger"], default="task")
    parser.add_argument("--model")
    parser.add_argument("--prices", type=float, nargs=3, metavar=("INPUT", "CACHED", "OUTPUT"),
                        help="Optional rates per million uncached input, cached input and output tokens")
    parser.add_argument("--with-peers", action="store_true", help="Keep other locally installed skills visible")
    parser.add_argument("--new-skill", type=Path)
    parser.add_argument("--old-skill", type=Path)
    parser.add_argument("--timeout", type=int, default=300, help="Seconds per Codex invocation")
    action.add_argument("--results", type=Path,
                        help="Validate JSONL model results and print a deterministic summary")
    args = parser.parse_args()
    if args.report:
        print(json.dumps(codex_report(args.report), ensure_ascii=False, indent=2))
        return
    if args.expected_runs < 1:
        parser.error("--expected-runs must be positive")
    if args.expected_trigger_runs is not None and args.expected_trigger_runs < 1:
        parser.error("--expected-trigger-runs must be positive")
    cases = read_cases(args.cases_file) if args.cases_file else load_cases(args.root, args.skill)
    if args.cases_file and args.skill:
        cases = [case for case in cases if case["skill"] == args.skill]
    if not cases:
        parser.error("No evaluation cases found")
    if not args.cases_file:
        validate_trigger_coverage(cases)
    if args.run_codex:
        report = run_codex(args, cases, parser)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if any(summary["errors"] for summary in report["variants"].values()):
            raise SystemExit(1)
    elif args.results:
        results = read_results(args.results, cases)
        print(json.dumps(summarize_results(results, cases, args.expected_runs, args.variants, args.expected_trigger_runs), ensure_ascii=False, indent=2))
    elif args.json:
        print(json.dumps(cases, ensure_ascii=False, indent=2))
    else:
        counts = Counter((case["skill"], case["kind"]) for case in cases)
        for (skill, kind), count in sorted(counts.items()):
            print(f"{skill}: {count} {kind}")
        print("Input validation only; model behavior has not been evaluated by this command.")


if __name__ == "__main__":
    main()
