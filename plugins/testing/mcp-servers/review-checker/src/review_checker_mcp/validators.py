"""确定性校验逻辑（9 用例级维度 + 1 语义一致性维度 = 10 维度）。

将 review-mode.md R2 表的判定规则实现为机器可校验的正则/阈值检查，
不依赖 LLM 推理。每个维度返回 Issue 列表， severity 严格对齐 R2 表。
"""

from __future__ import annotations

import re

from .schemas import (
    Issue,
    ScenarioType,
    SemanticFacts,
    Severity,
    TestCase,
    TestCaseSet,
)

# --- 正则模式（对齐 review-mode.md R2 表） ---

# 可执行性维度：占位符（P0）
PLACEHOLDER_PATTERN = re.compile(
    r"(\bxxx\b|某[个条]|按.{0,4}要求执行|执行对应操作|验证相关功能)"
)

# 可执行性维度：模糊预期（P1）
VAGUE_EXPECTED_PATTERN = re.compile(
    r"(?:结果|功能|配置|页面显示|布局|界面|显示|展示|提示信息|返回)?(?:正确|正常|符合预期|应生效|与测试目标一致)[。.!！\s]*"
)

# 字段规范维度：模糊词（P1）
VAGUE_WORD_PATTERN = re.compile(r"(?:^|[-，、\s])(?:等|之类|正确|正常|类似)(?=$|[-，、\s])")

# 字段规范维度：标题长度软指导阈值（对齐 test-standards.md）
TITLE_LENGTH_GUIDELINE = 40
# 超长标题例外判定关键词（notes 含任一即视为已记录例外）
TITLE_EXCEPTION_KEYWORDS = ("保留", "例外", "超长", "场景可区分", "环境标识", "前置条件", "快速识别")

# 可维护性维度：步骤引用其他用例（P2）
STEP_CROSS_REF_PATTERN = re.compile(r"执行\s*TC[_-]\w+|参考\s*TC[_-]\w+|延续\s*TC[_-]\w+")

# 可维护性维度：UI 绝对坐标/动态 selector（P2）
UI_ABSOLUTE_PATTERN = re.compile(
    r"坐标\s*\(?\d+|xpath\s*=|css_selector\s*=|\.click\(\)|动态\s*selector"
)

# 可自动化维度：模糊断言（P2）
VAGUE_ASSERT_PATTERN = re.compile(r"(页面显示正确|布局正常|界面正常|显示正确|展示正确)")

# 可读性（字段规范子项）：阈值与词表对齐 skill 的 knowledge/readability.md & writing-rules.md
READABILITY_CLAUSE_LIMIT = 40
READABILITY_TITLE_PREFIX = re.compile(r"^\s*(?:验证|测试)")
CLAUSE_SPLIT_PATTERN = re.compile(r"[，,；;。]")
INLINE_CODE_PATTERN = re.compile(r"`[^`]*`")
VERB_VARIANT_PAIRS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("点击", ("点选", "单击")),
    ("输入", ("录入", "键入")),
    ("选择", ("选中",)),
)
PREACH_NOISE_PATTERN = re.compile(
    r"(已回读|另验|另由|手工修改|手工改库|技术协作|无其他阻断|不先触发|其余条件|不代表|不计入"
    r"|不复用前组|不再重发|不重新登录|(?<!系统)(?<!日志)已记录.{0,8}(?:原|前|快照|数量|余额|状态|标识)"
    r"|(?:保存|记录|回读).{0,6}快照|(?:不用|不得用|不能用|不以|不能以|不可由|不能由).{0,18}(?:代替|冒充))"
)
RESULT_STEP_PREFIX_PATTERN = re.compile(r"^\s*步骤\s*\d+(?:\s*[~～\-—、,，至及和]\s*\d+)*\s*[:：]")
EXTERNAL_OR_FICTIONAL_FIXTURE_PATTERN = re.compile(
    r"(隔离\s*stub|受控响应篡改|可控服务端时钟|推进.{0,6}服务端时钟"
    r"|见数据表\s*[A-Za-z0-9_-]*|见\s*test-data|使用夹具\s*[A-Za-z0-9_-]+)",
    re.I,
)
NON_REPRODUCIBLE_DATA_PATTERN = re.compile(
    r"(生产环境|线上真实|沿用上一条|在上述状态下继续)"
)

def check_coverage(case_set: TestCaseSet) -> list[Issue]:
    """仅校验需求明确要求的适用场景，不从标题猜测覆盖率。"""
    if case_set.required_scenarios is None:
        return []
    present = {case.scenario for case in case_set.cases if case.scenario is not None}
    missing = set(case_set.required_scenarios) - present
    return [Issue(
        case_id="-", dimension="覆盖度", severity=Severity.P0,
        rule="明确要求的场景类型缺失 → P0", evidence=f"{kind.value} 类型用例为 0 条",
        suggestion=f"补充需求要求的 {kind.value} 场景",
        confirmation="candidate" if any(c.scenario is None for c in case_set.cases) else "confirmed",
    ) for kind in ScenarioType if kind in missing]

def check_priority_balance(case_set: TestCaseSet) -> list[Issue]:
    """比例不代表业务风险，优先级需结合需求人工评估。"""
    return []


def _results(value: str | list[str]) -> list[str]:
    return value.splitlines() if isinstance(value, str) else value


def _expectations(case: TestCase) -> list[str]:
    return _results(case.expected_results) + [
        result for checkpoint in case.checkpoints for result in checkpoint.expected_results
    ]


def _has_content(value: str | list[str]) -> bool:
    items = _results(value)
    return bool(items) and all(item.strip() for item in items)

def check_field_completeness(case: TestCase) -> list[Issue]:
    """字段规范维度（单用例）：必填字段缺失 → P0；模糊词 → P1。"""
    issues: list[Issue] = []

    required_fields = {
        "ID": case.id,
        "title": case.title,
        "priority": case.priority.value,
        "type": case.type,
        "steps": case.steps,
        "expected_results": case.expected_results,
    }
    for field_name, value in required_fields.items():
        if not _has_content(value):
            issues.append(
                Issue(
                    case_id=case.id,
                    dimension="字段规范",
                    severity=Severity.P0,
                    rule="必填字段缺失 → P0",
                    evidence=f"{field_name} 为空",
                    suggestion=f"补充 {field_name} 字段",
                )
            )

    for index, checkpoint in enumerate(case.checkpoints, 1):
        if not 1 <= checkpoint.after_step <= len(case.steps):
            issues.append(Issue(
                case_id=case.id, dimension="字段规范", severity=Severity.P0,
                rule="检查点必须引用实际步骤", evidence=f"checkpoints[{index}].after_step={checkpoint.after_step}",
                suggestion="使用从 1 开始且不超过步骤数的编号",
            ))
        if not _has_content(checkpoint.expected_results):
            issues.append(Issue(
                case_id=case.id, dimension="字段规范", severity=Severity.P0,
                rule="检查点结果缺失", evidence=f"checkpoints[{index}].expected_results 为空",
                suggestion="补充可判定的关键检查点结果",
            ))

    if VAGUE_WORD_PATTERN.search(case.title):
        issues.append(
            Issue(
                case_id=case.id,
                dimension="字段规范",
                severity=Severity.P1,
                confirmation="candidate",
                rule='模糊词命中（"等"/"之类"/"正确"/"正常"/"类似"）→ P1',
                evidence=f"title 含模糊词：{VAGUE_WORD_PATTERN.search(case.title).group()}",  # type: ignore[union-attr]
                suggestion="将 title 改为具体描述",
            )
        )

    # 标题长度软指导（对齐 test-standards.md 超长标题例外判定）
    # 软指导：> 40 字符且未记录例外 → P2；已记录例外（notes 含关键词）→ 不报
    if len(case.title) > TITLE_LENGTH_GUIDELINE:
        has_exception = any(kw in case.notes for kw in TITLE_EXCEPTION_KEYWORDS)
        if not has_exception:
            issues.append(
                Issue(
                    case_id=case.id,
                    dimension="字段规范",
                    severity=Severity.P2,
                    confirmation="candidate",
                    rule=f"标题长度 > {TITLE_LENGTH_GUIDELINE} 字符且未记录例外 → P2",
                    evidence=f"title 长度 {len(case.title)} 字符，notes 未记录例外",
                    suggestion="精简标题或在 notes 记录保留原因（如「场景可区分」「环境标识」）",
                )
            )
    return issues


def _readability_texts(case: TestCase) -> list[tuple[str, str]]:
    """可读性检查覆盖的文本：前置条件、步骤与全部预期结果。"""
    items = [(f"preconditions[{index}]", pre) for index, pre in enumerate(case.preconditions, 1)]
    items.extend((f"steps[{index}]", step) for index, step in enumerate(case.steps, 1))
    items.extend(("expected_results", result) for result in _expectations(case))
    return items


def _first_long_clause(text: str) -> str | None:
    """返回首个超过阈值的分句（忽略行内代码），没有则返回 None。"""
    cleaned = INLINE_CODE_PATTERN.sub("", text)
    for clause in CLAUSE_SPLIT_PATTERN.split(cleaned):
        clause = clause.strip()
        if len(clause) > READABILITY_CLAUSE_LIMIT:
            return clause
    return None


def check_readability(case: TestCase) -> list[Issue]:
    """字段规范的可读性子项：长句、动词混用、标题前缀。

    全部按 P2 候选输出，需人工确认；不新增维度，不影响 10 维度统计口径。
    """
    issues: list[Issue] = []

    if READABILITY_TITLE_PREFIX.match(case.title):
        issues.append(Issue(
            case_id=case.id, dimension="字段规范", severity=Severity.P2,
            confirmation="candidate",
            rule="可读性：标题以「验证」「测试」开头 → P2",
            evidence=f"title「{case.title}」缺少被测对象与条件",
            suggestion="改为「对象 - 条件 - 预期行为」，见 readability.md 标题规则",
        ))

    for label, text in _readability_texts(case):
        clause = _first_long_clause(text)
        if clause is not None:
            issues.append(Issue(
                case_id=case.id, dimension="字段规范", severity=Severity.P2,
                confirmation="candidate",
                rule=f"可读性：单句构件 > {READABILITY_CLAUSE_LIMIT} 字 → P2",
                evidence=f"{label} 含 {len(clause)} 字构件：{clause[:20]}…",
                suggestion="拆成两句或删修饰，保持信息不变",
            ))

    all_text = " ".join([case.title, *case.steps, *case.preconditions, *_expectations(case)])
    for preferred, variants in VERB_VARIANT_PAIRS:
        hit = next((variant for variant in variants if variant in all_text), None)
        if preferred in all_text and hit is not None:
            issues.append(Issue(
                case_id=case.id, dimension="字段规范", severity=Severity.P2,
                confirmation="candidate",
                rule="可读性：同一动作混用多种说法 → P2",
                evidence=f"同时出现「{preferred}」与「{hit}」",
                suggestion=f"统一使用「{preferred}」，见 readability.md 动词首选表",
            ))

    for label, text in _readability_texts(case):
        m_preach = PREACH_NOISE_PATTERN.search(INLINE_CODE_PATTERN.sub("", text))
        if m_preach:
            issues.append(Issue(
                case_id=case.id, dimension="字段规范", severity=Severity.P2,
                confirmation="candidate",
                rule="可读性：含防作弊免责说教或取证动作噪音 → P2",
                evidence=f"{label} 命中「{m_preach.group(0)}」",
                suggestion="执行删词脱水测试，删除默认正常废话、快照回读叮嘱与反面免责备注",
            ))

    for result in _results(case.expected_results):
        if RESULT_STEP_PREFIX_PATTERN.match(result):
            issues.append(Issue(
                case_id=case.id, dimension="字段规范", severity=Severity.P2,
                confirmation="candidate",
                rule="可读性：业务结果冠以「步骤 N：」行号索引 → P2",
                evidence=f"expected_results「{result[:24]}…」",
                suggestion="去掉行首「步骤 N：」前缀；确需中间断言时移入 checkpoints",
            ))

    return issues


def check_executability(case: TestCase) -> list[Issue]:
    """可执行性维度（单用例）：占位符 → P0；缺少可判定结果 → P1；步骤数不扣分。"""
    issues: list[Issue] = []

    for step in case.steps:
        if PLACEHOLDER_PATTERN.search(step):
            issues.append(
                Issue(
                    case_id=case.id,
                    dimension="可执行性",
                    severity=Severity.P0,
                    rule="占位符命中 → P0",
                    evidence=f"step 含占位符：{PLACEHOLDER_PATTERN.search(step).group()}",  # type: ignore[union-attr]
                    suggestion="替换占位符为具体值",
                )
            )

    for expected in _expectations(case):
        if VAGUE_EXPECTED_PATTERN.fullmatch(expected.strip()):
            issues.append(Issue(
                case_id=case.id, dimension="可执行性", severity=Severity.P1,
                rule="预期仅含模糊结论 → P1", evidence=f"预期缺少可观察结果：{expected}",
                suggestion="描述业务对象、结果及判定证据",
            ))

    return issues


def check_redundancy(case_set: TestCaseSet) -> list[Issue]:
    """冗余维度：title 相同或 steps 前 3 步一致 → P1；同测试点 >3 → P2。"""
    issues: list[Issue] = []
    cases = case_set.cases

    # title 相同或 steps 前 3 步一致
    for i, a in enumerate(cases):
        for b in cases[i + 1 :]:
            if a.title == b.title:
                issues.append(
                    Issue(
                        case_id=f"{a.id},{b.id}",
                        dimension="冗余",
                        confirmation="candidate",
                        severity=Severity.P1,
                        rule="title 相同 → P1",
                        evidence=f"用例 {a.id} 与 {b.id} title 相同",
                        suggestion="合并或区分标题",
                    )
                )
            elif a.steps[:3] == b.steps[:3] and len(a.steps) >= 3:
                issues.append(
                    Issue(
                        case_id=f"{a.id},{b.id}",
                        dimension="冗余",
                        confirmation="candidate",
                        severity=Severity.P1,
                        rule="steps 前 3 步一致 → P1",
                        evidence=f"用例 {a.id} 与 {b.id} 前 3 步一致",
                        suggestion="核对业务目标、条件与结果，仅等价场景考虑参数化",
                    )
                )

    # 同测试点用例数 > 3
    tp_counts: dict[str, int] = {}
    for case in cases:
        if case.test_point_id:
            tp_counts[case.test_point_id] = tp_counts.get(case.test_point_id, 0) + 1
    for tp_id, count in tp_counts.items():
        if count > 3:
            issues.append(
                Issue(
                    case_id="-",
                    dimension="冗余",
                    confirmation="candidate",
                    severity=Severity.P2,
                    rule="同测试点用例数 > 3 → P2",
                    evidence=f"测试点 {tp_id} 有 {count} 条用例",
                    suggestion="核对是否覆盖不同业务分支，不按数量删减",
                )
            )
    return issues


def check_traceability(case: TestCase, test_point_ids: list[str]) -> list[Issue]:
    """编号缺省仅提示，已填编号与基线不符时报告 P0。"""
    issues: list[Issue] = []
    if not test_point_ids:
        return issues
    if not case.test_point_id.strip():
        issues.append(
            Issue(
                case_id=case.id,
                dimension="溯源",
                severity=Severity.P2,
                confirmation="candidate",
                rule="测试点编号缺省",
                evidence="test_point_id 字段为空",
                suggestion="从正文核对对应规则，项目要求编号时补充",
            )
        )
    elif case.test_point_id not in test_point_ids:
        issues.append(
            Issue(
                case_id=case.id,
                dimension="溯源",
                severity=Severity.P0,
                rule="test_point_id 不在测试点清单中 → P0",
                evidence=f"test_point_id={case.test_point_id} 不在清单中",
                suggestion="核对需求，修正测试点 ID",
            )
        )
    return issues


def check_maintainability(case: TestCase) -> list[Issue]:
    """可维护性维度（单用例）：步骤跨引用未声明依赖 → P2；UI 绝对坐标 → P2。"""
    issues: list[Issue] = []
    precond_str = " ".join(case.preconditions)

    for step in case.steps:
        match = STEP_CROSS_REF_PATTERN.search(step)
        if match:
            # 提取引用的用例 ID（如 TC_001）检查是否在 preconditions 中声明
            ref_id = re.search(r"TC[_-]\w+", match.group())
            if ref_id and ref_id.group() not in precond_str:
                issues.append(
                    Issue(
                        case_id=case.id,
                        dimension="可维护性",
                        severity=Severity.P2,
                        rule="步骤引用其他用例但未在 preconditions 声明依赖 → P2",
                        evidence=f"step 含跨用例引用：{match.group()}，preconditions 未声明",
                        suggestion="在 preconditions 声明依赖或改为自包含步骤",
                    )
                )
        if UI_ABSOLUTE_PATTERN.search(step):
            issues.append(
                Issue(
                    case_id=case.id,
                    dimension="可维护性",
                    severity=Severity.P2,
                    confirmation="candidate",
                    rule="引用绝对坐标/动态 selector → P2",
                    evidence=f"step 含 UI 绝对引用：{UI_ABSOLUTE_PATTERN.search(step).group()}",  # type: ignore[union-attr]
                    suggestion="改用语义化定位（如元素文本/role）",
                )
            )
    return issues


def check_automation(case: TestCase) -> list[Issue]:
    """可自动化维度（单用例）：模糊断言 → P2；虚构夹具或外置暗号表跨文件引用 → P2。"""
    issues: list[Issue] = []

    assertion = VAGUE_ASSERT_PATTERN.fullmatch("\n".join(_expectations(case)))
    if assertion:
        issues.append(
            Issue(
                case_id=case.id,
                dimension="可自动化",
                severity=Severity.P2,
                rule="模糊断言 → P2",
                evidence=f"expected_results 含模糊断言：{assertion.group()}",  # type: ignore[union-attr]
                suggestion="改为可自动化断验的具体描述",
            )
        )

    for field_label, text in (
        *[("precondition", p) for p in case.preconditions],
        *[("step", s) for s in case.steps],
    ):
        m_fix = EXTERNAL_OR_FICTIONAL_FIXTURE_PATTERN.search(text)
        if m_fix:
            issues.append(
                Issue(
                    case_id=case.id,
                    dimension="可自动化",
                    severity=Severity.P2,
                    confirmation="candidate",
                    rule="依赖虚构未交付夹具或外置暗号数据表 → P2",
                    evidence=f"{field_label} 含「{m_fix.group(0)}」：{text}",
                    suggestion="在单条用例内直接内联真实可准备的状态与输入值，禁跨文件暗号表或虚构 stub",
                )
            )
    return issues


def check_test_data_dependency(case: TestCase) -> list[Issue]:
    """测试数据依赖维度（单用例）：绑定不可重建生产数据或隐式顺序耦合 → P2。"""
    issues: list[Issue] = []
    for precond in case.preconditions:
        m_dep = NON_REPRODUCIBLE_DATA_PATTERN.search(precond)
        if m_dep and not any(k in precond for k in ("脱敏", "测试环境", "可重置")):
            issues.append(
                Issue(
                    case_id=case.id,
                    dimension="测试数据依赖",
                    severity=Severity.P2,
                    confirmation="candidate",
                    rule="绑定不可重置生产数据或隐式前序状态 → P2",
                    evidence=f"precondition 含不可独立重建依赖「{m_dep.group(0)}」：{precond}",
                    suggestion="改写为测试环境可随时新建或重置的客观业务状态特征（禁止虚构未交付 stub）",
                )
            )
    return issues


def _extract_module_function_segment(case_id: str) -> str:
    """从 case_id 提取模块+功能段。

    如 TC_WEBHOOK_ADD_001 → WEBHOOK_ADD
    若无法提取（格式不符 TC_{模块}_{功能}_{序号}），返回 "unknown"。
    """
    parts = case_id.split("_")
    if len(parts) >= 4 and parts[0] == "TC":
        # TC_{模块}_{功能}_{序号} → 模块+功能段（去掉 TC 前缀和序号）
        return "_".join(parts[1:-1])
    return "unknown"


def check_precondition_state_conflicts(facts: list[SemanticFacts]) -> list[Issue]:
    """检测单用例抽取事实的直接矛盾，不把不同场景的前置条件当作冲突。"""
    issues: list[Issue] = []
    for fact in facts:
        states: dict[tuple[str, str], set[str]] = {}
        for condition in fact.preconditions:
            states.setdefault((condition.subject, condition.state), set()).add(condition.polarity)
        for (subject, state), polarities in states.items():
            if {"affirmative", "negation"} <= polarities:
                issues.append(Issue(
                    case_id=fact.case_id, dimension="语义一致性", severity=Severity.P0,
                    rule="同一用例对同一事实同时肯定和否定 → P0",
                    evidence=f"{fact.case_id}.preconditions[{subject}={state}] 同时为 affirmative/negation",
                    suggestion="核对原文及抽取结果，修正互斥前置条件",
                ))
    return issues

def check_input_outcome_conflicts(facts: list[SemanticFacts]) -> list[Issue]:
    """相同输入的不同结果仅作为候选；已知上下文不同则不报冲突。"""
    issues: list[Issue] = []
    entries = [(fact, inp) for fact in facts for inp in fact.inputs]
    for i, (a, inp_a) in enumerate(entries):
        for b, inp_b in entries[i + 1:]:
            if inp_a.input_signature != inp_b.input_signature or inp_a.expected_outcome == inp_b.expected_outcome:
                continue
            if a.test_point_id and b.test_point_id and a.test_point_id != b.test_point_id:
                continue
            context_differs = any(a.context[k] != b.context[k] for k in a.context.keys() & b.context.keys())
            states_a = {(p.subject, p.state, p.polarity) for p in a.preconditions if p.polarity != "unknown"}
            states_b = {(p.subject, p.state, p.polarity) for p in b.preconditions if p.polarity != "unknown"}
            if context_differs or (states_a and states_b and states_a != states_b):
                continue
            issues.append(Issue(
                case_id=a.case_id if a.case_id == b.case_id else f"{a.case_id},{b.case_id}",
                dimension="语义一致性", severity=Severity.P1, confirmation="candidate",
                rule="相同输入的预期不同，需核实完整业务上下文",
                evidence=f"{a.case_id}[{inp_a.input_signature}]→{inp_a.expected_outcome} vs {b.case_id}→{inp_b.expected_outcome}",
                suggestion="核对权限、配置、环境、时间条件及需求依据后再确认问题",
            ))
    return issues

def check_dependency_cycles(facts: list[SemanticFacts]) -> list[Issue]:
    """冲突类型 ③：数据依赖闭环。

    构建 case_id → dependencies 有向图，DFS 检测环 → P1。
    case_id 形如 "TC_A,TC_B,TC_C"（闭环路径）。
    """
    issues: list[Issue] = []

    # 构建邻接表
    graph: dict[str, list[str]] = {f.case_id: list(f.dependencies) for f in facts}

    visited: set[str] = set()
    finish_order: list[str] = []
    for start in sorted(graph):
        stack = [(start, False)]
        while stack:
            node, finished = stack.pop()
            if finished:
                finish_order.append(node)
            elif node not in visited:
                visited.add(node)
                stack.append((node, True))
                stack.extend((nbr, False) for nbr in reversed(graph[node])
                             if nbr in graph and nbr not in visited)

    reverse: dict[str, list[str]] = {node: [] for node in graph}
    for node, neighbors in graph.items():
        for nbr in neighbors:
            if nbr in reverse:
                reverse[nbr].append(node)
    visited.clear()
    for start in reversed(finish_order):
        if start in visited:
            continue
        component: set[str] = set()
        pending = [start]
        while pending:
            node = pending.pop()
            if node in visited:
                continue
            visited.add(node)
            component.add(node)
            pending.extend(reverse[node])
        if len(component) == 1 and start not in graph[start]:
            continue

        first = min(component)
        neighbor = next(nbr for nbr in graph[first] if nbr in component)
        parents: dict[str, str | None] = {neighbor: None}
        frontier = [neighbor]
        for node in frontier:
            if node == first:
                break
            for nbr in graph[node]:
                if nbr in component and nbr not in parents:
                    parents[nbr] = node
                    frontier.append(nbr)
        path: list[str] = []
        cursor: str | None = first
        while cursor is not None:
            path.append(cursor)
            cursor = parents[cursor]
        cycle = [first, *reversed(path)]
        members = ",".join(sorted(component))
        issues.append(Issue(
            case_id=members, dimension="语义一致性", severity=Severity.P1,
            rule="dependencies 有向图存在环 → P1",
            evidence=f"循环依赖成员：{members}；闭环示例：{'→'.join(cycle)}",
            suggestion="拆解循环依赖，将依赖改为自包含步骤后重新核对执行顺序",
        ))
    return issues


def check_semantic_conflicts(facts: list[SemanticFacts]) -> list[Issue]:
    """第 10 维度：语义一致性。

    输入：skill 侧 LLM 抽取的 SemanticFacts 列表。
    输出：Issue 列表，case_id 形如 "TC_A,TC_B"（冲突对）或
          "TC_A,TC_B,TC_C"（闭环）。

    内部执行 3 类确定性检测：
      - check_precondition_state_conflicts  # 类型 ①
      - check_input_outcome_conflicts       # 类型 ②
      - check_dependency_cycles             # 类型 ③
    """
    issues: list[Issue] = []
    issues.extend(check_precondition_state_conflicts(facts))
    issues.extend(check_input_outcome_conflicts(facts))
    issues.extend(check_dependency_cycles(facts))
    return issues


def validate_all(case_set: TestCaseSet) -> list[Issue]:
    """执行全部 9 维度校验，返回所有 Issue。"""
    issues: list[Issue] = []

    # 集合级维度
    issues.extend(check_coverage(case_set))
    issues.extend(check_priority_balance(case_set))
    issues.extend(check_redundancy(case_set))

    # 单用例级维度
    for case in case_set.cases:
        issues.extend(check_field_completeness(case))
        issues.extend(check_readability(case))
        issues.extend(check_executability(case))
        issues.extend(check_traceability(case, case_set.test_point_ids))
        issues.extend(check_maintainability(case))
        issues.extend(check_automation(case))
        issues.extend(check_test_data_dependency(case))

    return issues
