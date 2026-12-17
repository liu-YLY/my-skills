"""validate_points.py 的单元测试。"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from validate_points import check, main  # noqa: E402

HEADER = (
    "## 测试点清单\n\n"
    "| 编号 | 测试点 | 维度 | 设计方法 | 优先级 | 用例数（估） | 需求引用 | 来源 | 裁剪说明 |\n"
    "|------|--------|------|----------|--------|-------------|----------|------|----------|\n"
)
GOLD = Path(__file__).resolve().parents[5] / "docs/skill-evaluation/gold/test-points"


def codes(text: str, requirements: dict | None = None, budget: int | None = None) -> set[str]:
    issues, _ = check(text, requirements, budget)
    return {i.code for i in issues}


def test_gold_points_pass() -> None:
    seed = GOLD.parents[1] / "2026-11-17-test-point-cases.json"
    cases = {case["id"]: case for case in json.loads(seed.read_text(encoding="utf-8"))["cases"]}
    for i in range(1, 6):
        case = cases[f"TP-0{i}"]
        text = (GOLD / f"TP-0{i}.md").read_text(encoding="utf-8")
        issues, stats = check(text, case, None)
        assert [issue for issue in issues if issue.level == "error"] == [], (case["id"], issues)
        assert stats["covered_items"] == len(case["requirement_items"])


def test_detects_mixed_targets_duplicates_and_missing_fields() -> None:
    text = HEADER + (
        "| TP-01-01 | 验证登录成功并且页面展示正确 | 正向功能 | 场景法 | P0 | 2 | 登录 | 需求 | - |\n"
        "| TP-01-02 | 验证登录成功并且页面展示正确 | 正向功能 | 场景法 | P0 | 2 | 登录 | 需求 | - |\n"
        "| TP-01-03 | 密码错误锁定 | 状态联动 | 状态迁移 | P0 | 0 | - | 需求 | - |\n"
    )
    found = codes(text)
    assert {"TP_SINGLE_TARGET", "TP_DUPLICATE",
            "TP_TRACE_MISSING", "TP_CUT_RATIONALE"}.issubset(found)


def test_short_tp_id_is_valid() -> None:
    text = HEADER + (
        "| TP-03 | 登录成功 | 正向功能 | 场景法 | P0 | 1 | 登录 | 需求 | - |\n"
        "| TP-03-02 | 密码错误 | 反向校验 | 等价类+边界值 | P1 | 1 | 密码 | 需求 | - |\n"
    )
    assert "TP_ID_FORMAT" not in codes(text)


def test_budget_warning() -> None:
    text = HEADER + (
        "| TP-01-01 | 登录成功 | 正向功能 | 场景法 | P0 | 5 | 登录 | 需求 | - |\n"
        "| TP-01-02 | 密码错误 | 反向校验 | 等价类+边界值 | P1 | 5 | 密码 | 需求 | - |\n"
    )
    assert "TP_BUDGET" in codes(text, None, budget=8)


def test_requirement_coverage_error() -> None:
    text = HEADER + (
        "| TP-01-01 | 登录成功 | 正向功能 | 场景法 | P0 | 1 | 登录 | 需求 | - |\n"
    )
    requirements = {"requirement_items": ["登录", "未覆盖的退款规则"], "out_of_scope": []}
    assert "TP_REQUIREMENT_COVERAGE" in codes(text, requirements)


def test_only_planned_references_count(tmp_path, capsys):
    points = tmp_path / "points.md"
    points.write_text(HEADER + (
        "| TP-01 | 访客阅读文章 | 权限 | 场景法 | P1 | 1 | R10 / R2 | 需求 | R3 无依据 |\n"
        "| TP-02 | 附件下载 | 权限 | 场景法 | P1 | 0 | R4 | 需求 | 下载未排期 |\n"
        "\n待确认：R1 访客可否下载\n"
    ))
    seed = tmp_path / "requirements.json"
    seed.write_text(json.dumps({"requirement_items": ["R1", "R2", "R3", "R4", "R10"]}))
    assert main([str(points), "--requirements", str(seed), "--json"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["summary"]["covered_items"] == 2
    assert report["summary"]["deferred_items"] == 1
    assert [i["evidence"] for i in report["issues"] if i["code"] == "TP_REQUIREMENT_COVERAGE"] == ["R1", "R3"]


def test_planned_and_excluded_variants_do_not_double_count():
    text = HEADER + (
        "| TP-01 | 导出本店 | 权限 | 场景法 | P1 | 1 | 导出 | 需求 | - |\n"
        "| TP-02 | 导出分店 | 权限 | 场景法 | P1 | 0 | 导出 | 需求 | 分店不在本期 |\n"
    )
    issues, stats = check(text, {"requirement_items": ["导出"]}, None)
    assert not issues
    assert (stats["covered_items"], stats["deferred_items"]) == (1, 0)


def test_invalid_estimate_cannot_turn_a_cut_into_planned_coverage():
    text = HEADER + "| TP-01 | 下载 | 权限 | 场景法 | P1 | 0（待定 2 条） | 下载 | 需求 | 未确认 |\n"
    issues, stats = check(text, {"requirement_items": ["下载"]}, None)
    assert "TP_CASE_COUNT" in {i.code for i in issues}
    assert stats["covered_items"] == stats["cases"] == 0


def test_missing_target_cannot_cover_a_requirement():
    text = HEADER + "| TP-01 |  | 权限 | 场景法 | P1 | 1 | 下载 | 需求 | - |\n"
    issues, stats = check(text, {"requirement_items": ["下载"]}, None)
    assert "TP_FIELD_REQUIRED" in {i.code for i in issues}
    assert stats["covered_items"] == 0


def test_payment_risks_can_all_be_p0():
    text = HEADER + (
        "| TP-01 | 成功扣款一次 | 正向功能 | 场景法 | P0 | 1 | 支付 | 需求 | - |\n"
        "| TP-02 | 重复回调不重复扣款 | 异常与容错 | 场景法 | P0 | 1 | 幂等 | 需求 | - |\n"
    )
    issues, stats = check(text, None, None)
    assert not issues
    assert stats["p0"] == 2


def test_empty_table_blocks_case_generation():
    issues, summary = check(HEADER, None, None)
    assert summary["rows"] == 0
    assert [(i.code, i.level) for i in issues] == [("TP_EMPTY", "error")]
