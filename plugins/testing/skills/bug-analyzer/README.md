# bug-analyzer Skill

> Bug 根因分析与缺陷定位技能包，v1.3.0。
> 由原 test-engineer v7.0.0 拆分而来，专注逆向根因分析。

## 核心能力

- **五步定位法**：复现 → 隔离 → 定位 → 验证 → 报告
- **根因分析框架**：鱼骨图（人/机/料/法/环）+ 5 Whys + 因果链追溯
- **防御性用例反推**：基于根因输出防御性测试点清单（完整用例生成转交 test-case-engineer）
- **结构化报告**：标准根因分析报告模板

## 与 test-case-engineer 的关系

| 维度 | bug-analyzer | test-case-engineer |
|------|--------------|-------------------|
| 方向 | 逆向（Bug → 根因） | 正向（需求 → 用例） |
| 输入 | Bug 现象/日志/复现步骤 | 需求文档/代码变更 |
| 输出 | 根因报告 + 防御性测试点清单 | 测试用例 |
| 协作 | 完成后转交 test-case-engineer 生成完整用例 | — |

## 文件结构

```
bug-analyzer/
├── SKILL.md                          # 入口 + 核心流程（五步定位法）
├── knowledge/
│   ├── root-cause-frameworks.md      # 鱼骨图/5 Whys/因果链
│   ├── bug-patterns-index.md         # 指向 test-case-engineer 的共享缺陷模式库
│   ├── report-template.md            # 报告字段定义/填写规范/转交规则
│   ├── report-examples.md            # 两类完整报告示例（按需）
│   └── defensive-test-points.md      # 防御性测试点反推流程/5 类测试点/检查清单
├── integrations/
│   └── quickstart.md                 # 命令速查
└── test-prompts.json                 # 测试 prompt（10 条，含 2 条负例）
```

> 文档转换脚本为插件级共享，位于 `plugins/testing/skills/test-case-engineer/scripts/convert_docs.py`。

## 快速开始

1. 用户描述 Bug 现象（必填）+ 环境/复现步骤（可选）
2. Skill 自动触发，进入步骤 1 复现
3. 按五步定位法执行，步骤 1-4 内部连续分析不逐步暂停，步骤 5 披露报告和转交依据，已有授权内连续交付；仅需逐阶段审阅、缺资料、改变范围或未授权写操作时暂停
4. 输出根因分析报告 + 防御性测试点清单

## 触发关键词

Bug分析、根因、缺陷定位、复现、5 Whys、鱼骨图、NullPointerException、500错误、测试环境与预发不一致

## 版本历史

- v1.3.0 按可比样本、现场链路和反证定位。反馈频率、复现实验与修复验证分开记录。
- v1.2.4: 报告示例移到按需 knowledge/report-examples.md；压缩防御性测试点与缺陷模式索引；默认路径 21,100→12,390
- v1.2.3: 统一幂等测试点的一次业务副作用断言
- v1.2.2: 按已有授权连续交付并保留任务粒度
- v1.2.1: 按证据停止根因推理并区分未验证与证伪
- v1.2.0: 下沉报告模板与防御性测试细则，保留入口证据门禁并禁止无证据凑满 5 Whys
- v1.1.0: 适配 review 模式下 5 类反模式检查；输出不再逐步暂停、按已授权继续执行
- v1.0.0: 初始版本，五步定位法 + 根因分析框架 + 防御性用例反推 + 结构化报告
