# Testing Bundle Skill

> 测试能力 bundle 入口：统一路由到 8 个专业子 skill 和用例执行，覆盖策略、用例、执行、性能、缺陷根因、状态机、变更影响、前端测试准备和离线测试数据。

## 简介

Testing Bundle 是一个元 skill（meta skill），本身不实现具体测试能力，而是作为测试能力的统一入口，根据用户意图自动路由到对应的子 skill。

### 为什么需要 Bundle

插件包含 8 个专业子 skill 和 1 个用例执行 skill（可独立调用，也可经 bundle 路由）：
- `test-strategy-engineer`：专注项目级测试策略
- `test-case-engineer`：专注功能用例生成与用例评审（含规模化评审与干系人评审方案）
- `performance-test-engineer`：专注性能测试方案与瓶颈定位
- `bug-analyzer`：专注功能缺陷根因
- `state-machine-test-engineer`：专注状态机驱动的状态型需求测试（订单/审批/工单/会员等生命周期）
- `change-impact-analyzer`：从实际业务解释代码改动影响，生成测试内容与方式，需求和用例可选
- `frontend-test-preparation`：读前端代码建立导航索引，把需求映射到入口、角色、数据与检查点
- `test-data-generator`：根据项目字段、规则、关联与场景生成离线数据，或独立校验已有 JSON/JSONL/CSV
- `test-case-executor`：执行已有用例、续跑回归或按章程实际探索，保存现场证据并回填结果

用户提出"测试相关"请求时，可能需要其中任何一个，也可能多个协同。Bundle 解决三个问题：
1. **统一入口**：用户无需预先判断该用哪个 skill
2. **混合意图协同**：自动编排多 skill 协同流程（11 条混合意图链）
3. **依赖关系管理**：显式声明 bug-analyzer 对 test-case-engineer 知识库的依赖、state-machine-test-engineer 对可选 state-machine MCP Server 的依赖、test-case-engineer 评审模式对可选 review-checker MCP Server 的依赖

## 子 skill 说明

| 子 skill | 职责 | 核心工作流 |
|---------|------|----------|
| [test-strategy-engineer](../test-strategy-engineer/) | 项目级测试策略 | 五阶段：项目特征 → 风险矩阵 → 分层 → 范围准入准出 →（可选）资源附录 |
| [test-case-engineer](../test-case-engineer/) | 功能用例生成 | 四阶段：理解需求 → 提取测试点 → 编写用例 → 自检补全 |
| [performance-test-engineer](../performance-test-engineer/) | 性能测试方案+瓶颈定位 | 四阶段：需求理解 → 场景设计 → 瓶颈定位 → 转交判断 |
| [bug-analyzer](../bug-analyzer/) | 功能缺陷根因 | 五步定位法：复现 → 隔离 → 定位 → 验证 → 报告 |
| [state-machine-test-engineer](../state-machine-test-engineer/) | 状态机建模+场景穷举 | 五阶段：状态型需求识别 → 状态机建模 → 完整性检查 → 10类场景穷举 →（可选）MCP 增强 |
| [change-impact-analyzer](../change-impact-analyzer/) | 代码变更影响分析 | 业务路径 → 改动影响 → 测试内容与方式 → 报告 |
| [frontend-test-preparation](../frontend-test-preparation/) | 前端测试准备 | 导航索引 → 单需求映射 → 运行核实（条件具备时）→ 交接 |
| [test-data-generator](../test-data-generator/) | 离线数据生成与校验 | 整理 profile → inspect → generate/validate → 文件与独立校验报告 |
| [test-case-executor](../test-case-executor/) | 已有用例执行与按章程探索 | 逐例执行/续跑 → 取证与回填；探索按章程记录发现 |

## 路由规则

完整路由规则、意图解析三要素、九路单意图路由、11 条混合意图链、使用示例与反例黑名单见 [SKILL.md](SKILL.md)（唯一权威源，不在本 README 重复维护）。单一意图直接调用专业 Skill；已有用例执行/续跑/探索走 test-case-executor，仅准备数据时直接调用 test-data-generator，不重新生成用例。

## 安装方式

### 方式 1：整体安装（推荐）

```
skills/
├── testing-bundle/              ← 本 skill（路由入口）
├── test-strategy-engineer/      ← 子 skill（项目级策略）
├── test-case-engineer/          ← 子 skill（用例生成）
├── performance-test-engineer/   ← 子 skill（性能测试）
├── bug-analyzer/                ← 子 skill（Bug 分析）
├── state-machine-test-engineer/ ← 子 skill（状态机测试）
├── change-impact-analyzer/      ← 子 skill（变更影响分析，链 6 协同）
├── frontend-test-preparation/   ← 子 skill（前端测试准备，链 9 协同）
├── test-data-generator/         ← 子 skill（离线数据生成/校验，链 8 协同）
└── test-case-executor/          ← 用例执行（可独立调用，也可经 bundle 路由）
```

获得完整测试能力，bundle 自动路由，无需用户判断该用哪个子 skill。

### 方式 2：按需安装

- 只需项目级策略 → 仅安装 `test-strategy-engineer`
- 只需用例生成 → 仅安装 `test-case-engineer`
- 只需性能测试 → 仅安装 `performance-test-engineer`
- 只需 Bug 分析 → 仅安装 `bug-analyzer`（缺陷模式库引用会降级）
- 只需状态机测试 → 仅安装 `state-machine-test-engineer`（可选再装配套 MCP Server 进入增强模式）
- 只需变更影响分析 → 仅安装 `change-impact-analyzer`
- 只需前端测试准备 → 仅安装 `frontend-test-preparation`
- 只需离线造数/校验 → 仅安装 `test-data-generator`，按其 [运行指南](../test-data-generator/integrations/quickstart.md) 准备 Python 依赖；无需 MCP
- 只需已有用例执行/续跑/探索 → 仅安装 `test-case-executor`
- 不安装 `testing-bundle` 时，用户需自行判断该用哪个子 skill

## 知识库依赖

- `bug-analyzer` 依赖 `test-case-engineer/knowledge/bug-patterns.md`（缺陷模式库），通过相对路径 `../test-case-engineer/knowledge/bug-patterns.md` 引用
- `test-strategy-engineer` 与 `performance-test-engineer` 的知识库独立，不与其他子 skill 共享
- `state-machine-test-engineer` 知识库独立（含 4 个行业状态机模板：订单退款/审批流/会员/工单）；可选调用 `state-machine-testing-mcp` Server 做 Schema 校验与可视化，未安装时降级为纯 LLM 推理
- `test-case-engineer` 评审模式可选调用 `review-checker-mcp` Server 做 10 维度确定性校验（9 维度用例级校验 + 1 维度语义一致性冲突检测），未安装时降级为纯 LLM 推理
- `test-data-generator` 使用自身脚本、Schema 和项目 profile，不依赖其他 Skill 或 MCP；Faker 为可选依赖。数据校验通过不代表系统测试、数据库导入或压测通过

## 文件结构

```
testing-bundle/
├── SKILL.md                       # 入口（路由规则 + 协同流程）
├── README.md                      # 本说明文档
├── CHANGELOG.md                   # 版本变更记录
├── knowledge/
│   ├── mixed-intent-chains.md     # 11 条混合意图链详细步骤流
│   ├── routing-fallbacks.md       # 失败模式、上下文 schema 与路由/安装反例
│   └── usage-examples.md          # 11 个典型路由演示对话与首次上手引导
└── test-prompts.json              # 路由验证 prompt
```

版本变更见 [CHANGELOG.md](CHANGELOG.md)。

---

**相关文档**：
- [SKILL.md](SKILL.md) - 完整路由规则与协同流程
- [CHANGELOG.md](CHANGELOG.md) - 版本变更记录
- [test-strategy-engineer](../test-strategy-engineer/) - 项目级测试策略子 skill
- [test-case-engineer](../test-case-engineer/) - 功能用例生成子 skill
- [performance-test-engineer](../performance-test-engineer/) - 性能测试子 skill
- [bug-analyzer](../bug-analyzer/) - 功能缺陷根因分析子 skill
- [state-machine-test-engineer](../state-machine-test-engineer/) - 状态机测试子 skill
- [change-impact-analyzer](../change-impact-analyzer/) - 变更影响分析子 skill（链 6 协同使用，亦可单独使用）
- [frontend-test-preparation](../frontend-test-preparation/) - 前端测试准备子 skill（链 9 协同使用，亦可单独使用）
- [test-data-generator](../test-data-generator/) - 离线测试数据生成与校验子 skill（链 8 协同使用，亦可单独使用）
- [test-case-executor](../test-case-executor/) - 已有用例执行、续跑与按章程探索 skill
