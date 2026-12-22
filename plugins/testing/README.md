# Testing Bundle Plugin

> 测试能力 plugin，提供项目级测试策略、功能用例生成、性能测试、Bug 根因分析、状态机驱动的状态型需求测试、变更影响分析、前端测试准备、离线测试数据生成与校验、测试评审看板和测试文档整理。
>
> testing-bundle 按用户意图路由到 8 个专业子 skill 和用例执行；前端测试准备仅在明确要求读前端代码、定位入口或维护页面索引时接入。各能力均可独立调用。

## 版本

**版本历史**：详见 [skills/testing-bundle/CHANGELOG.md](skills/testing-bundle/CHANGELOG.md)（当前版本以 skill frontmatter 与 plugin manifest 为准）

## 能力矩阵

| Skill | 版本 | 类型 | 职责 |
|---|---|---|---|
| [testing-bundle](skills/testing-bundle/) | v3.10.0 | 元 skill / 路由入口 | 10 个能力路由（8 个专业子 skill + 用例执行与探索）+ 11 条混合意图链 |
| [test-strategy-engineer](skills/test-strategy-engineer/) | v1.4.0 | 子 skill | 项目策略、迭代计划、专项风险与发布就绪评估 |
| [test-case-engineer](skills/test-case-engineer/) | v9.21.0 | 子 skill | 需求拆分与评审 / 功能用例生成与定向修订 / 测试点提取与去重 / 最终文件校验 |
| [performance-test-engineer](skills/performance-test-engineer/) | v1.2.7 | 子 skill | 负载设计、发起与完成统计、证据驱动的瓶颈定位（资源与架构层） |
| [bug-analyzer](skills/bug-analyzer/) | v1.3.0 | 子 skill | Bug 根因分析（代码逻辑层）：五步定位法 / 鱼骨图 / 5 Whys |
| [state-machine-test-engineer](skills/state-machine-test-engineer/) | v1.8.1 | 子 skill | 状态机驱动的状态型需求测试：10 类场景穷举 |
| [change-impact-analyzer](skills/change-impact-analyzer/) | v1.6.0 | 协同 skill | 固定 PR 版本，分列改动范围与影响范围，沿业务链路说明测试方式（链 6 协同，可独立使用） |
| [test-data-generator](skills/test-data-generator/) | v1.1.1 | 子 skill | 项目规则配置 → 可重复数据、边界与异常配方 → 场景验收与独立文件校验 |
| [frontend-test-preparation](skills/frontend-test-preparation/SKILL.md) | v1.0.1 | 子 skill | 前端导航索引、需求入口和测试前置（链 9） |
| [test-case-executor](skills/test-case-executor/SKILL.md) | v0.8.0 | 可独立调用 / bundle 可路由 | 逐例执行、回归续跑与已知问题复测 |
| [exploratory-testing](skills/exploratory-testing/SKILL.md) | v0.3.2 | 可独立调用 / bundle 可路由 | 按范围、风险或指定路线探索，根据现场分支并核实结果 |
| [test-review-board](skills/test-review-board/SKILL.md) | v1.2.0 | 独立 skill | 六种业务视图、离线 HTML、用例双向定位、来源和设计缺口 |
| [business-flow-diagram](skills/business-flow-diagram/SKILL.md) | v1.1.0 | 独立 skill | 按业务问题选图，默认业务侧，可选技术侧或双版，支持图片、离线 HTML 和 Mermaid |
| [test-doc-organizer](skills/test-doc-organizer/SKILL.md) | v1.2.0 | 独立 skill | 整理测试说明、结果和交接记录，按需调用业务图解配图 |

用 `$test-case-engineer` 编写手工用例时，默认在内部核对测试点。要求清单或正式追溯时走完整流程。默认 Markdown 按[写作规范](skills/test-case-engineer/knowledge/writing-rules.md)逐条分块并校验最终文件，项目有专用模板时沿用项目校验方式。

test-data-generator 可独立调用，也可经 bundle 路由或链 8 协同；使用 Python 3.11 和其 scripts/requirements.txt，Faker 使用可选 requirements-faker.txt，无需 MCP。数据校验通过只表示已声明约束通过，系统执行保持 not_run。使用方式见 [运行指南](skills/test-data-generator/integrations/quickstart.md)（v1.1.1）。

[frontend-test-preparation](skills/frontend-test-preparation/SKILL.md) v1.0.1：从本机定制版迁入，保留入口与交接模板两个文件。用于读取前端代码、增量维护分层索引，再按单需求准备入口、角色、数据与检查点；运行核实遵循当次授权。作为 bundle 第 8 个专业子 skill 接入（链 9 协同），页面测试按上下文区分设计与实际执行。

评审看板随插件安装，可直接调用。用现有需求、测试点和用例准备 `review.json`，生成泳道图、单流程图、状态图、规则表、决策树或时间线。查看 [内置样例与生成命令](skills/test-review-board/references/template-data.md)。

只需要一张图讲清业务流程、状态或数据规则时，直接用 `$business-flow-diagram`。例如「画图说明关闭自动续费后，付费权益什么时候结束」。查看 [业务侧和技术侧样例](skills/business-flow-diagram/references/examples.md)。

用 `$test-doc-organizer` 整理测试说明、结果和交接记录。需要把流程、状态变化或等待条件画进正文时，按需调用 `$business-flow-diagram`。

用 `$test-case-executor` 执行已有用例，用 `$exploratory-testing` 从产品范围、风险目标、指定路线或已有章程开展实际探索。探索模式记录实际触达的状态、发现和证据。只编写探索章程时走用例设计流程。 [按需录屏](skills/test-case-executor/references/evidence-capture.md#按需录屏)

**可选配套**：[state-machine-testing MCP Server](mcp-servers/state-machine-testing/) v0.8.7 — 为 state-machine-test-engineer 提供 5 个工具（build / validate / generate / export / coverage，协议层 stdio + HTTP 已端到端联调验证），未安装时降级为纯 LLM 推理。

评审 MCP：[review-checker](mcp-servers/review-checker/) v0.4.2 支持业务结果数组、可选关键检查点和候选问题分离统计；只提供 stdio 传输。

## 路由架构

```
用户测试请求 → testing-bundle（按意图路由，按依赖组织协同）
              ├── test-strategy-engineer
              ├── test-case-engineer
              ├── performance-test-engineer
              ├── bug-analyzer
              ├── state-machine-test-engineer
              ├── change-impact-analyzer
              ├── frontend-test-preparation
              └── test-data-generator
```

详细的意图解析三要素、单意图路由表与 11 条混合意图链见 [skills/testing-bundle/SKILL.md](skills/testing-bundle/SKILL.md)。

## 多 runtime 适配

| Runtime | manifest 位置 | 安装命令 |
|---|---|---|
| Claude Code | `.claude-plugin/plugin.json` | `/plugin install testing-bundle@my-skill-marketplace` |
| Cursor | `.cursor-plugin/plugin.json` | 通过 npx skills add 或手动复制 |
| Codex | `.codex-plugin/plugin.json` | 通过 npx skills add 或手动复制 |

## 目录结构

```
testing/
├── .claude-plugin/plugin.json        # Claude Code plugin manifest
├── .cursor-plugin/plugin.json        # Cursor plugin manifest
├── .codex-plugin/plugin.json         # Codex plugin manifest
├── README.md                         # 本文件
├── mcp-servers/
│   ├── review-checker/               # 用例评审 MCP（stdio）
│   └── state-machine-testing/        # 可选 MCP Server（Python 3.11+）
│       ├── src/state_machine_testing_mcp/
│       ├── tests/{unit,integration,fixtures}
│       ├── pyproject.toml
│       └── README.md
└── skills/
    ├── testing-bundle/               # 路由入口 + CHANGELOG
    ├── test-strategy-engineer/       # 项目级策略
    ├── test-case-engineer/           # 功能用例生成（含 bug-patterns.md，被 bug-analyzer 引用）
    │   └── scripts/{convert_docs.py,requirements.txt}
    ├── performance-test-engineer/    # 性能测试
    ├── bug-analyzer/                 # Bug 根因（bug-patterns-index 指向 test-case-engineer）
    ├── state-machine-test-engineer/  # 状态机测试
    ├── frontend-test-preparation/    # 前端测试准备（链 9 协同，含 references/handoff-template.md）
    ├── test-case-executor/           # 用例执行（可独立调用）
    ├── exploratory-testing/          # 探索性测试（可独立调用）
    ├── change-impact-analyzer/       # 协同 skill（链 6，随 plugin 整体安装）
    ├── test-review-board/            # 独立测试评审看板（HTML 样板、生成器和测试）
    ├── business-flow-diagram/       # 独立业务图解（选图、业务侧和技术侧样例）
    ├── test-doc-organizer/          # 测试文档整理（成稿示例和评估素材）
    └── test-data-generator/          # 离线数据生成/校验（链 8，含 Python 脚本与 Schema）
```

## 关键依赖说明

**bug-analyzer 依赖 test-case-engineer**：bug-analyzer 的 SKILL.md 通过相对路径 `../test-case-engineer/knowledge/bug-patterns.md` 引用缺陷模式库。单独安装 bug-analyzer 时该路径会失效，根因分析步骤 2/3 的"对照缺陷模式库"能力会降级（仍有通用模式兜底）。**建议与 test-case-engineer 一起安装**。

## 相关文档

- 根目录 [README.md](../../README.md) — 项目总览与安装方式
- [skills/testing-bundle/CHANGELOG.md](skills/testing-bundle/CHANGELOG.md) — 版本历史
- [../../docs/superpowers/specs/2026-07-04-testing-skills-expansion-design.md](../../docs/superpowers/specs/2026-07-04-testing-skills-expansion-design.md) — 测试能力扩展设计
- [../../docs/superpowers/specs/2026-07-18-state-machine-testing-design.md](../../docs/superpowers/specs/2026-07-18-state-machine-testing-design.md) — 状态机测试设计
