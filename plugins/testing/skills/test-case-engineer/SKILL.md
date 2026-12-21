---
name: test-case-engineer
version: 9.21.0
description: >-
  Use when analyzing or decomposing business requirements, reviewing PRDs,
  writing, revising, or reviewing test cases and single-feature test strategies.
  Triggers on: 测试用例、测试点、用例修订、用例评审、单功能测试策略、需求拆分、需求分析、需求评审、QA.
  For bug root cause analysis or defect localization, use bug-analyzer instead.
  For project-level test strategy or test layering, use test-strategy-engineer instead.
keywords:
  - QA
  - 测试用例
  - 测试点
  - 用例评审
  - 单功能测试策略
  - AI赋能
  - Prompt策略
  - 需求结构化
---

# 测试用例工程师

沿用指定或项目既有格式，默认按用例分块。每条有独立价值，可单独执行。按业务流程集中同类规则，标题点明意图，步骤与预期顺序对应，力求 5–10 秒读懂。

## 编写手工用例

新编手工用例按下面三步完成。已有用例只补指定场景时走定向修订。默认 Markdown 先读[写作规则](knowledge/writing-rules.md)的模板和字段契约。用户或项目已有格式、字段、编号时优先沿用。材料充分时直接交付，中间分析和测试点留在内部。明确要测试点清单、正式追溯基线或项目要求完整流程时，再走[完整流程](test-case-engineer-core.md)相应阶段。

1. **确定验收依据。** 沿业务流程核对角色、触发、起始状态、结果和后续影响。只替换已确认修订涉及的条件，分清需求、实现与待确认项。对每条硬性预期反问“相反结果也符合材料吗”。若也符合，保留可验收部分，将影响判断的分歧列为待确认。区分测试预置与产品要求。材料只规定最终结果时，记录中间状态，不自行规定写入时刻。用户限定资料时只用指定材料。
2. **设计能暴露错误的场景。** 从一个可达样本出发，逐一改变关键条件，让其他门槛保持满足。推演哪些错误只在条件同时成立或操作交错时出现，在同一对象、同一时序中检查触发动作、中间结果与副作用。多对象分别核对谁改变、谁应继续或保持。时间与数量给出起点、单位、等号和相邻值。区分受理和完成，负向结果写明观察区间、处理终点和证据。只用可获得的测试能力，未具备的写明限制。涉及汇总或筛选时，分别核对规定的分类、小计、总量与实际对象集合。反查每条规则及例外，合并只能发现相同错误的同路径检查，保留不同条件与结果的对应关系。
3. **写出并核验交付物。** 逐条给出可独立准备的数据和状态，动作和预期按顺序对应，各尽量不超过五项，不凑数。按[风险分级](knowledge/test-standards.md)选优先级和类型。默认 Markdown 每条以 `### TC_模块_功能_001: 对象 - 条件和业务结果` 开头，模块和功能用英文代号。每条分行列 `- 优先级: P1`、`- 类型: functional`（按实际选择），再写前置、`测试步骤:` 编号列表和 `业务结果:` 列表。避免整篇表格或外层代码围栏。影响共用状态时写清理动作。

**文件交付**直接写最终文件，运行 `python3 -B "$SKILL_ROOT/scripts/validate_cases.py" "最终文件路径" --mode generate`。对照实际用例数确认全部解析、非零、无 error，修订后重跑，校验后不改版式。用户或项目另有格式时改用配套校验。只报告最终文件实际结果、保留警告原因和影响验收的问题。纯聊天或校验受限时标明检查边界，不能把草稿结果套在最终正文上。交付外部团队、正式测试计划、含 P0 或超过 20 条时按[阶段 4](test-case-engineer-core.md)处理独立评审。

## 其他任务

按需读一次，连续交付。仅缺关键输入、范围变化、写入未授权或用户要求先审时暂停。

- **需求拆分或分析**：读 [核心流程](test-case-engineer-core.md) 阶段 1。只要分析就交付业务变化、带依据的规则和影响判断的疑问，到此为止。
- **提取或拆分测试点**：按核心流程阶段 1–2，从业务结果找独立验证目标，合并等价场景并校验。另要用例时继续编写。
- **定向修订**：明确只改措辞、编排或补指定场景时，先读核心流程「定向修订」和「阶段 4」。要求先评审再改时走评审。
- **纯重构无行为变化**：直接列回归验证清单（序号、验证项、关联变更、优先级）。探索式测试另列章程（时间盒、范围、关注点、证据、退出条件）。
- **已有用例评审**：读 [评审流程](knowledge/review-mode.md)、[编排](knowledge/case-arrangement.md)、[测试标准](knowledge/test-standards.md)。只按授权修订。
- **需求评审**：按 [需求评审](knowledge/requirement-review.md) 审 PRD 并跑 [校验器](scripts/validate_requirement_review.py) `--prd`，不直接生成用例。

缺陷定位转 `bug-analyzer`，状态机建模或穷举先用 `state-machine-test-engineer`，批量造数用 `test-data-generator`，单条用例仍须自包含。

## 按需读取

- 需要补充产品背景时查 [产品知识](knowledge/products/)。查资料读 [项目知识](knowledge/project-knowledge.md)，仅转换文档或准备环境时读 [工具指南](integrations/quickstart.md)。
- 示例和扩展按二级标题只读所需小节。
- `$SKILL_ROOT` 为本文件所在绝对目录。执行命令前核对输入路径在项目范围内，保留原文件名，用参数数组或引号传参，禁止拼接、二次求值或执行用户命令串。Git 范围只允许已校验且无 shell 元字符的分支、标签或提交哈希。
