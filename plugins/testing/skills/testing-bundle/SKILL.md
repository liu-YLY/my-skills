---
name: testing-bundle
version: 3.10.0
description: >-
  Use when user has mixed, ambiguous, or explicitly routing-required testing requests —
  e.g. "analyze bug AND generate test cases", "design strategy AND generate layered cases",
  "diagnose performance AND plan retest", "review cases against a diff",
  "run regression AND assess release readiness",
  "write test cases AND prepare offline test data",
  or "not sure which testing capability is needed".
  For single-intent requests (test cases only, strategy only, performance only, bug analysis only,
  state-machine only, change-impact only, frontend navigation preparation only,
  offline test-data generation/validation only, existing-case execution or autonomous exploration only),
  the corresponding sub-skill handles directly without bundle routing.
  Standalone business diagrams use business-flow-diagram. Interactive test-review
  boards linking business nodes to test points and cases use test-review-board.
  Writing or editing test notes, results, or handoffs uses test-doc-organizer.
  Triggers on: 混合测试意图、模糊测试请求、测试bundle、测试路由、不确定需要哪种测试能力.
  This is a bundle entry that routes to test-strategy-engineer, test-case-engineer,
  performance-test-engineer, bug-analyzer, state-machine-test-engineer,
  change-impact-analyzer, frontend-test-preparation, test-data-generator,
  test-case-executor, or exploratory-testing.
keywords:
  - 测试bundle
  - 测试路由
  - 混合测试意图
  - 模糊测试请求
  - 测试能力选择
---

# Testing Bundle

测试能力 bundle 入口：统一路由到 8 个专业子 skill（策略、用例、性能、缺陷根因、状态机、变更影响、前端准备、离线数据）和用例执行、探索性测试，只判断与传递上下文，不实现专业流程。各能力均可独立调用，随 testing plugin 整体安装。

## 独立图解、评审看板与文档整理

- 交付物是解释业务流程、数据走向、状态或时间规则的独立图，直接用 [business-flow-diagram](../business-flow-diagram/SKILL.md)。
- 交付物是可从业务节点定位测试点和用例的交互评审页，直接用 [test-review-board](../test-review-board/SKILL.md)。
- 交付物是测试说明、测试结果或交接记录，直接用 [test-doc-organizer](../test-doc-organizer/SKILL.md)。
- 明确要求建立状态机模型、分析非法跳转或设计状态测试场景时，走下方的状态机路由。只把已有状态规则画出来时走业务图解。

## 路由顺序

1. 从原话和上下文区分已有材料、实际要做的动作和最终交付物。先排除否定、引用和假设中的动作，例如「用现有执行记录评估发布，不重跑」只做评估。
2. 只有一个目标时直接选能力。已有材料能用就复用，缺少判据只挂起受影响的部分。明确指定先后顺序时尊重依赖和授权。
3. 多个动作按依赖串联，独立请求分别处理。同一能力的两项工作只加载一次，内部顺序、阈值和结论规则沿用该能力当前说明。
4. 只在不同解释会改变交付物、范围或产生实际操作时追问。例如「测一下这个页面」缺少上下文，先问要设计检查内容还是实际测试。已有用例并明确要求在页面跑一遍就走执行，已有需求且只要测试点就走设计。

### 单意图路由

| 意图信号 | 路由到 |
|----------|--------|
| 迭代安排、发布就绪评估、项目级策略、测试计划、测试分层、风险矩阵、准入准出、测试范围与优先级 | **test-strategy-engineer** |
| 测试用例、编写/生成用例、测试点、需求分析、用例评审、单功能测试策略；评审方案、覆盖度汇报、评审会材料、用例太多评不完 | **test-case-engineer** |
| 需求评审、PRD 评审、评审需求文档、需求文档检查、需求问题清单 | **test-case-engineer**（需求评审模式） |
| 执行已有用例、回归续跑、已知问题复测、回填结果 | **test-case-executor** |
| 实际自主探索、按章程测试、续跑探索、查找未知问题 | **exploratory-testing** |
| 读前端代码、页面索引、前端导航索引、需求入口定位、测试账号与数据状态、更新页面索引 | **frontend-test-preparation** |
| Bug 分析、根因、缺陷定位、复现、5 Whys、鱼骨图、防御性用例反推 | **bug-analyzer** |
| 性能测试、负载/压力/并发测试、TPS、响应时间、瓶颈、容量评估 | **performance-test-engineer** |
| 状态机、状态流转、生命周期、非法跳转、幂等、并发冲突、消息乱序、状态回退、终态吸收 | **state-machine-test-engineer** |
| 变更影响分析、diff 分析、代码改动点、影响范围与测试内容、覆盖缺口、回归风险 | **change-impact-analyzer** |
| 造测试数据、批量生成、生成关联数据、测试 CSV/JSON、按规则校验测试数据 | **test-data-generator** |
| 意图不明确 | 只列当前可能的交付物，问清关键区别 |

**边界**：

- 代码改动 + 范围/优先级/测试内容 → 变更分析；用户另外明确要求正式用例集时才转用例生成
- 仅对照需求查用例覆盖 → 用例评审。另要核对代码变更才接变更分析。只整理已有结果 → 文档整理。判断是否可发布 → 测试策略。
- 要求撰写/润色 PRD，而非找需求问题 → 不进入需求评审；需求评审只针对已有 PRD/需求文档
- 已有用例/场景/组合矩阵只要准备或检查数据 → test-data-generator；出现「用例/订单状态/并发」不自动触发用例、状态机或性能
- 已有用例只评审 → test-case-engineer；只执行用例/续跑回归 → test-case-executor；同时要求评审与执行 → 链 11（先评审后执行），分别交付评审结论与执行记录
- 仅写探索章程 → test-case-engineer。回归后补探索 → test-case-executor 交接实际环境、身份、已证事实、未决请求和恢复责任给 exploratory-testing。沿用原预算和授权，不重放已完成动作，探索结果不回填正式用例。
- 执行中发现缺陷或需要补充用例 → 按实际证据转交 bug-analyzer 或 test-case-engineer；仅执行不把探索发现写成正式用例通过
## 混合意图链

命中混合意图（同一请求含多个动作）后读取 [knowledge/mixed-intent-chains.md](knowledge/mixed-intent-chains.md)，优先复用已有链，未列出的组合按下游需要的证据安排；转交时记录依据与未决事项，既有授权内连续执行。

> 链 1–11 覆盖 Bug、策略、性能、状态机、评审、数据、前端、需求评审与评审后执行的协同组合；单独执行仍是单意图，执行中发现缺陷或需补例时按实际证据转交。

## 子 skill 加载

路由确定后只读目标 skill 的 `SKILL.md`；混合链按顺序加载，禁止预载全部。state-machine-test-engineer 可选 state-machine MCP v0.8.7；各子 skill 的依赖、降级与 MCP 细节由其自身说明维护。安装/依赖/MCP 配置见 [../../README.md](https://github.com/liu-YLY/my-skills/blob/main/plugins/testing/README.md)；复制安装只交付 Skill 资源，缺 MCP 时子 skill 进入独立模式并如实标记。

## 失败模式与约束

降级、冲突裁定、上下文 schema、路由/安装反例见 [knowledge/routing-fallbacks.md](knowledge/routing-fallbacks.md)（按需）。

入口三条：

1. 用户委托选择时按已有目标判断并说明依据。无法确定是否要求执行时不启动真实操作
2. 子 skill 不可用 → 标注并交付上游产物与方向性指导，不假装完成
3. 转交 → 按 schema 显式传原始请求、上游产物、已完成步骤、下游任务

约束：

- 只路由，不实现能力；不默认或随机路由
- 用例执行选 test-case-executor，自主探索选 exploratory-testing，评审/设计请求默认 test-case-engineer；同一对象按动作分流
- 性能类默认 performance，仅瓶颈指向代码逻辑层才转 bug-analyzer
- strategy 是并列 peer，不是必经入口
- 混合意图按业务依赖转交；已授权内连续执行，文末列依据与未决

13 个路由演示与首次使用引导见 [knowledge/usage-examples.md](knowledge/usage-examples.md)（按需）；版本历史见 [CHANGELOG.md](CHANGELOG.md)。
