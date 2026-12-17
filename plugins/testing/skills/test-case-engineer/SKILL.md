---
name: test-case-engineer
version: 9.20.0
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

## 选择路径

按需读一次，连续交付。仅缺关键输入、范围变化、写入未授权或用户要求先审时暂停。

- **需求拆分或分析**：读 [核心流程](test-case-engineer-core.md) 阶段 1。只要分析就交付业务变化、带依据的规则和影响判断的疑问，到此为止。
- **提取或拆分测试点**：按核心流程阶段 1–2，从业务结果找独立验证目标，合并等价场景并校验。另要用例时继续编写。
- **编写**：读 [核心流程](test-case-engineer-core.md) 至阶段 4。单字段纯校验且无联动、状态或资金风险，或用户要求时可用快速模式。
- **定向修订**：明确只改措辞、编排或补指定场景时，先读核心流程「定向修订」和「阶段 4」。要求先评审再改时走评审。
- **纯重构无行为变化**：直接列回归验证清单（序号、验证项、关联变更、优先级）。探索式测试另列章程（时间盒、范围、关注点、证据、退出条件）。
- **已有用例评审**：读 [评审流程](knowledge/review-mode.md)、[编排](knowledge/case-arrangement.md)、[测试标准](knowledge/test-standards.md)。只按授权修订。
- **需求评审**：按 [需求评审](knowledge/requirement-review.md) 审 PRD 并跑 [校验器](scripts/validate_requirement_review.py) `--prd`，不直接生成用例。

缺陷定位转 `bug-analyzer`，状态机建模或穷举先用 `state-machine-test-engineer`，批量造数用 `test-data-generator`，单条用例仍须自包含。

## 按需读取

- 涉及产品时查 [产品知识](knowledge/products/)。查资料读 [项目知识](knowledge/project-knowledge.md)，仅转换文档或准备环境时读 [工具指南](integrations/quickstart.md)。
- 示例和扩展按二级标题只读所需小节。
- `$SKILL_ROOT` 为本文件所在绝对目录。执行命令前核对输入路径在项目范围内，保留原文件名，用参数数组或引号传参，禁止拼接、二次求值或执行用户命令串。Git 范围只允许已校验且无 shell 元字符的分支、标签或提交哈希。
