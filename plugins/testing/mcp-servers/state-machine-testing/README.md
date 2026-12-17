# State Machine Testing MCP Server

> 配套 state-machine-test-engineer skill 的 Python MCP Server v0.8.7：提供状态机建模/校验/穷举/导出/覆盖度 5 个工具，作为 skill 的可选增强引擎。

> **实现状态**：已实现 pydantic Schema、5 个工具及 stdio / streamable-http 传输。当前版本校验结果区分机器检查与待人工核实项，测试记录见本次交付报告。`build_state_machine` 为确定性实现（行业模板加载，不内置 LLM；自由文本建模由调用方 skill 的 LLM 完成）。skill 安装本 Server 后进入增强模式，未安装时降级为独立模式。

## 简介

本 MCP Server 是 testing-bundle v3.0.0 的配套组件，位于 `plugins/testing/mcp-servers/state-machine-testing/`。

**本质**：自己写给自己用的 MCP Server，让纯 markdown 的 skill 能调用 Python 写的确定性计算逻辑（Schema 校验/穷举/覆盖度），不依赖 LLM 推理这些本该确定的事。

**与 skill 的关系**：
- skill 是主，Server 是复核器（Server 校验失败不影响 skill 输出）
- skill 独立可用，未安装 Server 时降级为纯 LLM 推理
- 安装 Server 后 skill 进入"增强模式"，获得 Schema 校验、Mermaid 可视化、覆盖度报告

## 技术栈

| 项 | 选择 | 理由 |
|---|---|---|
| 语言 | Python 3.11+ | 与项目现有 scripts/convert_docs.py 一致 |
| MCP SDK | `mcp` 官方 Python SDK | 协议标准、跨 Host 复用 |
| Schema 校验 | pydantic v2 | 类型安全、错误信息详细 |
| 传输 | stdio（默认）+ streamable-http（`--transport http`，已联调验证） | 本地用 stdio，远端用 HTTP |
| LLM 调用 | 无（v0.2.0 起 `build_state_machine` 为确定性模板加载） | 5 个工具全部为确定性计算 |

## 工具集（5 个）

| 工具名 | 用途 | 输入 | 输出 | 是否调 LLM |
|---|---|---|---|---|
| `build_state_machine` | 确定性加载行业模板作为建模起点；纯需求文本时返回建模指引（建模由调用方 LLM 完成） | 需求文本 + 可选 industry_template | StateMachineBuildResult | 否 |
| `validate_state_machine` | 校验状态机完整性与一致性 | StateMachine | ValidationReport | 否 |
| `generate_scenarios` | 基于状态机穷举 10 类场景 | StateMachine | ScenarioList | 否 |
| `export_artifacts` | 导出为 Markdown / JSON / Mermaid | StateMachine + Scenarios | ExportResult | 否 |
| `check_coverage` | 覆盖度检查 | StateMachine + Scenarios | CoverageReport | 否 |

### 工具签名

```python
@mcp.tool()
def build_state_machine(
    requirement: str,
    object_hint: str | None = None,
    industry_template: str | None = None
) -> StateMachineBuildResult: ...

@mcp.tool()
def validate_state_machine(
    state_machine: StateMachine,
    strict: bool = True
) -> ValidationReport: ...

@mcp.tool()
def generate_scenarios(
    state_machine: StateMachine,
    scenario_types: list[str] | None = None,
    evidence_filter: str | None = None
) -> ScenarioList: ...

@mcp.tool()
def export_artifacts(
    state_machine: StateMachine,
    scenarios: ScenarioList | None = None,
    formats: list[Literal["markdown", "json", "mermaid"]],
    output_dir: str = "./state-machine-outputs"
) -> ExportResult: ...

@mcp.tool()
def check_coverage(
    state_machine: StateMachine,
    scenarios: ScenarioList
) -> CoverageReport: ...
```

详细签名与返回结构见 [设计文档 §3.3](../../../../docs/superpowers/specs/2026-07-18-state-machine-testing-design.md#33-工具详设)。

## 校验与覆盖契约

- C0 检查重复状态、初始态、端点和明确合法／禁止冲突；C5 返回 `not_checked`，不因严格模式升级失败。`manual_review_required` 单独提示需求核实。
- 转换按源状态、事件、目标和守卫条件计覆盖；禁止规则按引用及具体尝试目标核对。`transition_id` / `forbidden_id` 不能掩盖错误结构。
- 通配禁止规则生成具体尝试目标；禁止覆盖率统计规则命中数，不代表全部目标组合均已执行。
- 无引用时仅完整且唯一匹配的场景计覆盖，歧义和错误结构列入 `unmatched_scenarios`。依据标签存在不代表业务事实已核实。

## 核心 Schema（pydantic）

```python
class EvidenceType(str, Enum):
    EXPLICIT = "需求明确"
    INFERRED = "合理推理"
    PENDING = "待确认"

class State(BaseModel):
    name: str
    meaning: str
    is_terminal: bool = False
    is_initial: bool = False
    entry_events: list[str] = []
    invariants: list[str] = []

class Transition(BaseModel):
    from_state: str
    to_state: str
    event: str
    guards: list[str] = []
    side_effects: list[str] = []
    evidence_type: EvidenceType
    source: str = ""

class ForbiddenTransition(BaseModel):
    from_state: str
    to_state: str | Literal["*"]
    reason: str
    evidence_type: EvidenceType

class StateMachine(BaseModel):
    meta: StateMachineMeta
    states: list[State]
    transitions: list[Transition]
    forbidden: list[ForbiddenTransition] = []

class Scenario(BaseModel):
    id: str
    title: str
    current_state: str
    trigger_event: str
    precondition: str
    expected_target_state: str
    forbidden_states: list[str]
    risk_type: Literal[
        "legal_transition", "illegal_transition",
        "guard_violation", "idempotency",
        "concurrency", "message_reorder",
        "timeout_retry", "data_consistency",
        "access_control", "failure_recovery"
    ]
    related_objects: list[str]
    evidence_type: EvidenceType
    source: str
    notes: str = ""
```

**关键约束**：`Transition` 和 `Scenario` 的 `evidence_type` 是必填字段，pydantic 会在校验时报错，保证依据标签存在；标签不能证明业务事实已核实。

完整 Schema 见 [设计文档 §3.4](../../../../docs/superpowers/specs/2026-07-18-state-machine-testing-design.md#34-核心数据结构-schemapydantic)。

## 安装

### 前置条件

- Python 3.11+
- pip 或 uv

### 安装步骤

```bash
cd plugins/testing/mcp-servers/state-machine-testing/
pip install -e .
# 或使用 uv
uv pip install -e .
```

依赖清单（pyproject.toml）：

```toml
[project]
name = "state-machine-testing-mcp"
version = "0.8.7"
requires-python = ">=3.11"
dependencies = [
    "mcp>=0.9.0,<2.0.0",  # 2.0.0 移除了 mcp.server.fastmcp 模块
    "pydantic>=2.0",
    "pyyaml>=6.0",
]
```

### 验证安装

```bash
python -m state_machine_testing_mcp.server --help
```

应输出 5 个工具的帮助信息。

## 配置 Trae MCP 客户端

详见 [state-machine-test-engineer/integrations/quickstart.md](../../skills/state-machine-test-engineer/integrations/quickstart.md)。

## 目录结构

```
plugins/testing/mcp-servers/state-machine-testing/
├── pyproject.toml                      # 依赖声明
├── README.md                           # 本文档
├── src/
│   └── state_machine_testing_mcp/
│       ├── __init__.py
│       ├── server.py                   # MCP Server 入口（注册 5 个工具）
│       ├── schemas.py                  # pydantic 模型
│       ├── builders.py                 # build_state_machine 实现
│       ├── validators.py               # validate_state_machine 实现（9 项检查）
│       ├── generators.py               # generate_scenarios 实现（10 类穷举）
│       ├── exporters.py                # export_artifacts 实现（Markdown/JSON/Mermaid）
│       ├── coverage.py                 # check_coverage 实现
└── tests/
    ├── unit/
    │   ├── test_schemas.py
    │   ├── test_validators.py
    │   ├── test_generators.py
    │   ├── test_exporters.py
    │   ├── test_coverage.py
    │   └── test_builders.py
    ├── integration/
    │   ├── test_mcp_protocol.py
    │   ├── test_end_to_end.py
    │   └── test_skill_integration.py
    └── fixtures/
        ├── order_refund_state_machine.json
        └── approval_flow_state_machine.json
```

## 错误处理

| 错误场景 | 处理策略 | 返回码 |
|---|---|---|
| Schema 校验失败 | 返回详细错误清单（字段路径+原因） | 400 + ValidationError |
| 状态机含死锁状态 | 标 warning，不拒绝执行 | 200 + warnings[] |
| 状态机含悬挂状态 | 标 warning，不拒绝执行 | 200 + warnings[] |
| 状态机为空 | 拒绝执行 | 400 + EmptyInputError |
| `generate_scenarios` 输入 `scenario_types` 含未知类型 | 忽略未知类型，标 warning | 200 + warnings[] |
| `export_artifacts` 输出目录无写权限 | 返回错误，建议备选目录 | 400 + PermissionError |
| `build_state_machine` 指定不存在的行业模板 | 返回可用模板清单（不静默降级为空模型） | 200 + ambiguities[] |
| 未捕获异常 | 返回 500 + 通用错误信息 + trace_id | 500 + InternalError |

**关键设计**：死锁/悬挂是质量问题不是协议错误，返回 200 + warnings 让 skill 决定是否阻塞。

## 9 项完整性检查（validate_state_machine）

1. 每个状态有明确含义
2. 每个状态有进入条件（除初始态）
3. 每个非终态有退出路径
4. 终态真的不可变化（无出边）
5. 禁止转换无遗漏（覆盖所有非法跳转）
6. 状态变化有副作用定义
7. 依据类型已标注（无遗漏）
8. 无悬挂状态（unreachable）
9. 无死锁状态（deadlock，非终态但无出边）

## 10 类场景穷举（generate_scenarios）

| risk_type | 中文 | 说明 |
|---|---|---|
| `legal_transition` | 合法转换 | 验证 PRD 明确的转换路径 |
| `illegal_transition` | 非法转换 | 验证 forbidden 规则被正确拒绝 |
| `guard_violation` | 条件不满足 | 守卫条件不满足时的拒绝行为 |
| `idempotency` | 重复事件与幂等 | 同一事件重复触发的处理 |
| `concurrency` | 并发事件 | 多事件同时触发的最终状态 |
| `message_reorder` | 消息乱序 | 异步消息乱序到达的状态正确性 |
| `timeout_retry` | 超时与重试 | 超时后的状态变化与重试幂等性 |
| `data_consistency` | 数据一致性 | 转换后关联对象的数据一致性 |
| `access_control` | 权限控制 | 不同角色触发转换的权限校验 |
| `failure_recovery` | 失败后恢复路径 | 转换失败后的状态恢复策略 |

## 覆盖度报告（check_coverage）

`timeout_retry` 的适用性只说明需要核对这类场景。自动候选进入 `pending_confirmation`，不沿用正常路径的目标。提供经核对的场景时将 `evidence_type` 设为「需求明确」，在 `source` 标明结果依据，`expected_target_state` 填模型中已定义的状态。出处内容需要评审者核实。

`scenario_type_coverage` 仍统计所有场景。只有候选或旧版「合理推理」时，适用的超时重试仍列为缺口，关联的需求与设计基线也不因此增加覆盖。

```python
class CoverageReport(BaseModel):
    transition_coverage: float       # 每条转换至少有 1 个合法场景
    forbidden_coverage: float        # 每条禁止转换至少有 1 个非法场景
    scenario_type_coverage: dict[str, int]  # 10 类场景类型分布
    evidence_distribution: dict[str, int]   # 依据类型分布（需求明确/合理推理/待确认）
```

## 测试

```bash
# 单元测试（含 4 个行业模板的 schema 合规性验证）
pytest tests/unit/ -v

# 集成测试（含 MCP 协议真实调用：stdio 握手 / 工具清单 / call_tool / HTTP 传输 / 降级信号）
pytest tests/integration/ -v

# 覆盖率（目标 ≥90%）
pytest tests/ --cov=state_machine_testing_mcp --cov-report=term-missing
```

测试数量以本次执行记录为准（单元（含 4 个行业模板 schema 合规）/ 集成（含 MCP 协议真实调用））。测试覆盖：
- 4 个行业模板全部可解析且 schema 合规
- 9 项完整性检查每项至少 1 个 pass + 1 个 fail 用例
- 10 类场景穷举每类至少 1 个验证用例（含 access_control 默认生成、concurrency 事件组合、待确认必填 reason 约束）
- MCP 协议层：stdio 握手、tools/list（5 工具）、call_tool 往返、非法 payload 错误返回、streamable-http 传输
- skill 协作契约：validate → generate 流水线、Server 不可达时的降级信号

## 开发

### 本地开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 类型检查
mypy src/

# 格式化
black src/ tests/
ruff check src/ tests/
```

### 添加新工具

1. 在 `src/state_machine_testing_mcp/` 下新建模块
2. 在 `server.py` 中注册工具
3. 在 `tests/unit/` 下添加单测
4. 更新本 README 与 skill 的 quickstart.md

## 隐私与安全

- Server 本地运行，5 个工具全部为确定性计算（v0.2.0 起 `build_state_machine` 为行业模板加载，不内置 LLM），不发任何数据出本机
- HTTP 传输模式默认仅监听 127.0.0.1，仅本机可访问

## 版本历史

- v0.8.7: 超时重试候选保留原转换和副作用，旧版推断不再计入有效覆盖。
- v0.8.6: 重复操作场景保留转换、守卫与副作用，适用性声明只产生待核实的候选。
- v0.8.5: 校验失败场景的唯一转换关联与允许目标
- v0.8.4: 沿映射依据来源传播需复核结论
- v0.8.3: 禁止撤去失败运行证据后提升已确认通过率
- v0.8.2: 通过真实协议保留分层覆盖及导出基线信息
- v0.8.1: 单独核算已确定模型覆盖并区分缺失执行输入
- v0.8.0: 增加需求模型场景设计与执行的分层覆盖契约
- v0.7.0: 增加有来源依据的稳定追溯与定向失效传播
- v0.6.0: 增加有限流程结束路径和安全属性验证边界
- v0.5.0: 增加失败阶段并保留未知和条件目标的待确认状态
- v0.4.6: 排除错误匹配和待确认场景的适用性完成计数
- v0.4.5: 去除知识示例对未知权限和超时规则的断言
- v0.4.4: 根据显式重试能力生成场景
- v0.4.3: 按宿主工具能力探测并区分业务与连接错误
- v0.4.2: 分开报告适用缺口排除项和未知项
- v0.4.1: 按适用性生成场景并保留未知业务目标
- v0.4.0: 增加三态场景适用性契约
- v0.3.3: 校准四个行业模板的分支与引用契约
- v0.3.2: 统一模型和场景规范并校验示例
- v0.3.1: 修正守卫失败的分支目标语义
- v0.3.0: 结构校验与需求完整性分开判定；按转换目标、事件、守卫和规则引用计算覆盖（不再依赖关键词粗判）
- v0.2.0: MCP 协议层端到端联调验证（stdio + streamable-http）；`build_state_machine` 去占位，改为确定性行业模板加载（不内置 LLM）；新增 HTTP 传输与 `--host/--port` 参数；新增协议测试与 skill 协作契约测试（52 项全绿）；依赖锁定 mcp < 2.0.0 并新增 pyyaml
- v0.1.0: 首版，5 个工具（build/validate/generate/export/coverage）+ pydantic Schema + 9 项检查 + 10 类穷举

## 待后续版本

- 节点树存储（状态机模型与场景的 JSON 持久化）
- Note 驱动增量重算
- 多 Agent 分工
- 外部 MCP 集成（TestCaseLab/Jira/Confluence）

---

**相关文档**：
- [state-machine-test-engineer SKILL.md](../../skills/state-machine-test-engineer/SKILL.md) - 配套 skill
- [quickstart.md](../../skills/state-machine-test-engineer/integrations/quickstart.md) - 配置指南
- [设计文档](../../../../docs/superpowers/specs/2026-07-18-state-machine-testing-design.md) - 完整设计 spec
- [MCP 协议规范](https://modelcontextprotocol.io/) - 协议官方文档
