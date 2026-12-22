# 项目结构

> 从 README.md 拆分，包含目录树与文件职责说明。

```
my-skill/
├── .gitignore                     # Git 忽略文件配置
├── README.md                      # 项目说明文档（本文件）
├── AGENTS.md                      # 跨工具通用 Agent 工作规范（TRAE/Cursor/Codex/Cline）
│
├── .claude-plugin/                # Claude Code plugin marketplace 注册
│   └── marketplace.json           # 列出 testing-bundle + wechat-formatter 两个 plugin
│
├── .darwin-results/               # darwin-skill 评估结果（本地产物，已移出版本跟踪）
│
├── scripts/                       # 项目级工具脚本
│   └── install-testing-bundle.ps1 # 测试 bundle 本地安装脚本（plugin 模式兜底）
│
├── plugins/                       # Plugin 目录（每个子目录 = 一个独立 plugin）
│   ├── testing/                   # Plugin: testing-bundle
│   │   ├── .claude-plugin/
│   │   │   └── plugin.json        # Claude Code plugin manifest
│   │   ├── .cursor-plugin/
│   │   │   └── plugin.json        # Cursor plugin manifest
│   │   ├── .codex-plugin/
│   │   │   └── plugin.json        # Codex plugin manifest
│   │   ├── skills/                # runtime 扫描此目录加载 skill
│   │   │   ├── testing-bundle/    # 测试能力 Bundle（九路路由入口）
│   │   │   │   ├── SKILL.md       # 入口（路由规则 + 9 条混合意图链）
│   │   │   │   ├── README.md      # Bundle 说明文档
│   │   │   │   ├── CHANGELOG.md   # bundle 版本变更记录
│   │   │   │   └── test-prompts.json
│   │   │   ├── test-strategy-engineer/  # 测试策略工程师 v1.4.0
│   │   │   │   ├── SKILL.md       # 入口（策略、计划、风险与发布评估）
│   │   │   │   ├── README.md
│   │   │   │   ├── knowledge/     # risk-matrix / test-pyramid / entry-exit / templates
│   │   │   │   ├── integrations/
│   │   │   │   └── test-prompts.json
│   │   │   ├── test-case-engineer/  # 测试用例工程师 v9.21.0
│   │   │   │   ├── SKILL.md
│   │   │   │   ├── test-case-engineer-core.md
│   │   │   │   ├── README.md
│   │   │   │   ├── knowledge/     # 知识库（bug-patterns.md + review-mode.md：10 维度评审 + 修订闭环 + 增量评审 + 报告文件化，bug-analyzer 共享引用）
│   │   │   │   ├── integrations/
│   │   │   │   ├── scripts/
│   │   │   │   └── docs/
│   │   │   ├── performance-test-engineer/  # 性能测试工程师 v1.2.7（资源/架构层）
│   │   │   │   ├── SKILL.md       # 入口（三条路径 + 四阶段 + USE 方法）
│   │   │   │   ├── README.md
│   │   │   │   ├── knowledge/     # load-models / metrics / bottleneck-patterns / use-method
│   │   │   │   ├── integrations/
│   │   │   │   └── test-prompts.json
│   │   │   ├── bug-analyzer/      # Bug 分析师 v1.3.0（代码逻辑层）
│   │   │   │   ├── SKILL.md       # 入口 + 核心流程（五步定位法）
│   │   │   │   ├── README.md
│   │   │   │   ├── knowledge/     # 含 bug-patterns-index.md 指向 ../test-case-engineer/knowledge/bug-patterns.md
│   │   │   │   ├── integrations/
│   │   │   │   └── scripts/
│   │   │   ├── state-machine-test-engineer/  # 状态机测试工程师 v1.8.1（状态型需求）
│   │   │   │   ├── SKILL.md       # 入口（五阶段流程 + 10 类场景穷举）
│   │   │   │   ├── state-machine-core.md
│   │   │   │   ├── README.md
│   │   │   │   ├── knowledge/     # state-modeling / scenario-types / completeness-check / anti-patterns + 4 行业模板
│   │   │   │   ├── integrations/  # quickstart.md（含 state-machine-testing MCP Server 安装）
│   │   │   │   └── test-prompts.json
│   │   │   ├── frontend-test-preparation/  # 前端测试准备（链 9 协同）
│   │   │   │   ├── SKILL.md       # 分层索引、增量更新与单需求映射
│   │   │   │   └── references/handoff-template.md
│   │   │   ├── change-impact-analyzer/  # 变更影响分析师 v1.6.0（链 6 协同，亦可独立使用）
│   │   │   │   ├── SKILL.md       # 入口、固定 PR 快照与按需追踪
│   │   │   │   ├── README.md
│   │   │   │   ├── knowledge/     # diff-modes / cross-impact-analysis / report-template / anti-patterns
│   │   │   │   └── test-prompts.json
│   │   │   ├── test-case-executor/ # 逐例执行与回归续跑
│   │   │   ├── exploratory-testing/ # 自主探索、验证发现与复盘
│   │   │   ├── test-review-board/  # 独立评审看板，含 HTML 样板、JSON 示例、生成与校验脚本
│   │   │   ├── business-flow-diagram/  # 独立业务图解，含选图、双版与 SVG 泳道时序图样例
│   │   │   ├── test-doc-organizer/  # 独立测试文档整理，含成稿示例与评估素材
│   │   │   └── test-data-generator/  # 离线数据生成与校验 v1.1.1（链 8 协同，亦可独立使用）
│   │   │       ├── SKILL.md       # profile 整理、生成/校验模式与交付边界
│   │   │       ├── knowledge/     # 输入协议、生成校验和扩展边界
│   │   │       ├── integrations/  # Python 运行指南与安全约束
│   │   │       ├── scripts/       # run_data.py、engine/ 与依赖清单
│   │   │       ├── schemas/       # profile 与报告 Schema
│   │   │       ├── examples/      # 字段、关联、异常与组合矩阵配置
│   │   │       ├── tests/
│   │   │       └── test-prompts.json
│   │   └── mcp-servers/               # 配套 MCP Server（可选增强）
│   │       ├── review-checker/         # review-checker MCP Server v0.4.2（评审 10 维度校验）
│   │       │   ├── src/review_checker_mcp/
│   │       │   │   ├── server.py       # MCP 工具注册（review_test_cases / generate_report）
│   │       │   │   ├── schemas.py      # pydantic 模型
│   │       │   │   └── validators.py   # 10 维度校验逻辑
│   │       │   ├── tests/
│   │       │   ├── README.md
│   │       │   └── pyproject.toml
│   │       └── state-machine-testing/  # state-machine-testing MCP Server v0.8.7（状态机校验）
│   │           ├── src/state_machine_testing_mcp/
│   │           └── tests/
│   │
│   └── wechat-formatter/          # Plugin: wechat-formatter
│       ├── .claude-plugin/
│       │   └── plugin.json        # Claude Code plugin manifest
│       ├── .cursor-plugin/
│       │   └── plugin.json        # Cursor plugin manifest
│       ├── .codex-plugin/
│       │   └── plugin.json        # Codex plugin manifest
│       └── skills/
│           └── wechat-formatter/  # 微信公众号排版技能 v3.0.16（6 种风格 + :::module 高级排版 + Brand Profile）
│               ├── SKILL.md
│               ├── README.md
│               ├── test-prompts.json
│               ├── templates/     # 6 种风格模板 + template-index.md
│               ├── styles/        # 6 种风格 CSS（apple/casual-chat/cyber/deep-dive/tech-blog/tutorial）
│               ├── references/    # formatting-rules.md + wechat-markdown.md
│               ├── examples/      # sample-input + 6 sample-output + layout-modules-example
│               ├── scripts/       # md2wechat.py + tests/
│               ├── knowledge/     # wechat-traps.md + module-design.md + brand-profile-spec.md
│               ├── brand/         # brand-profile.md（v3.0.0 新增 Brand Profile 配置）
│               ├── layout/        # layout-modules.md + modules-base.css（v3.0.0 新增高级排版模块）
│               └── integrations/  # quickstart.md（本地操作速查）
│
├── docs/                         # 项目文档（从 README 拆分）
│   ├── skills-overview.md        # 技能详细介绍
│   ├── installation.md           # 安装指南
│   ├── project-structure.md      # 项目结构（本文件）
│   ├── skill-evaluation/         # 评测标准、数据与报告（入口见 README.md）
│   └── superpowers/              # 设计 spec 与 plan
│
├── .trae/                         # TRAE IDE 专用配置
│   └── rules/                     # TRAE 自动注入的硬约束规则（alwaysApply: true）
│       ├── git-commit-message.md  # Conventional Commits 提交信息硬约束
│       └── git-workflow.md        # 分支保护/命名/PR流程/版本历史保护硬约束
│
└── rules/                         # 规则文档源（跨工具通用，不自动注入）
    ├── git-commit-message.md      # Git 提交信息规范（完整版）
    └── no-formatting.md           # 代码格式化规范
```
