# testing-bundle 使用示例与快速上手

> 本文件承载 testing-bundle 的完整演示对话与首次使用引导，由 [SKILL.md](../SKILL.md) 按需加载：仅当用户想看路由演示或首次安装配置时读取，路由决策本身不依赖本文件。

## 使用示例

### 示例 1：Bug 根因分析（自动路由到 bug-analyzer）

```
用户：线上出现重复扣款 Bug，用户反馈偶发，帮我分析根因

testing-bundle:
  → 意图判断：Bug 根因分析
  → 路由到 bug-analyzer
  → 执行五步定位法
  → 输出根因分析报告 + 防御性测试点清单
```

### 示例 2：混合意图 Bug + 用例（链 1 协同）

```
用户：分析这个重复扣款 Bug 的根因，并补充测试用例防止再次出现

testing-bundle:
  → 意图判断：混合（分析 + 生成）
  → 路由到 bug-analyzer 执行根因分析
  → bug-analyzer 输出防御性测试点清单

🔴 CHECKPOINT · bug-analyzer 完成：展示防御性测试点清单与转交依据，继续已授权的分析；缺关键信息、改变范围或未授权写操作时再询问。

  → 转交 test-case-engineer 基于清单生成完整用例
  → 输出根因分析报告 + 完整测试用例
```

### 示例 3：意图不明确（追问）

🔴 **CHECKPOINT · 意图不明确时强制追问**：不得"默认路由"，必须列出 9 个能力让用户选择。

```
用户：我有个测试相关的问题

testing-bundle:
  → 意图判断：不明确
  → 追问用户：
    "请告诉我您需要哪类帮助：
     A. 项目级测试策略（test-strategy-engineer）
     B. 用例生成与评审（test-case-engineer）
     C. 前端测试准备（frontend-test-preparation）
     D. Bug 根因（bug-analyzer）
     E. 性能测试方案/瓶颈定位（performance-test-engineer）
     F. 状态机驱动的状态型需求测试（state-machine-test-engineer）
     G. 变更影响分析（change-impact-analyzer）
     H. 离线测试数据生成/校验（test-data-generator）
     I. 已有用例执行/续跑/按章程探索（test-case-executor）"
```

### 示例 4：测试策略（自动路由到 strategy）

```
用户：我们要启动一个新项目的测试，需要制定测试策略，包括风险矩阵和测试分层

testing-bundle:
  → 意图判断：项目级测试策略（关键词：测试策略、风险矩阵、测试分层）
  → 路由到 test-strategy-engineer
  → 执行五阶段流程：项目特征→风险矩阵→分层→CHECKPOINT→范围准入准出
  → 输出测试策略报告
```

### 示例 5：性能测试方案（自动路由到 performance）

```
用户：我们的支付系统要做性能测试，预期峰值 5000 TPS，关注 P99 响应时间

testing-bundle:
  → 意图判断：性能测试方案设计（关键词：性能测试、TPS、响应时间）
  → 路由到 performance-test-engineer
  → 执行阶段 1-2：性能需求理解 + 测试场景设计

🔴 CHECKPOINT · performance 阶段 2 后：展示性能测试方案与转交依据，按已有授权继续需要的瓶颈定位。

  → 输出性能测试方案（负载模型 + 场景 + 指标阈值）
```

### 示例 6：策略 + 用例协同（链 2 协同）

```
用户：制定项目级测试策略，并按策略生成分层用例

testing-bundle:
  → 意图判断：混合（策略 + 用例）
  → 路由到 test-strategy-engineer 执行项目级策略设计
  → strategy 输出分层策略 + 优先级 + 准入准出

🔴 CHECKPOINT · strategy 完成：展示分层策略、优先级与未决事项，继续已授权的用例生成。

  → 转交 test-case-engineer 按分层策略生成对应层用例
  → 输出测试策略 + 分层测试用例
```

### 示例 7：状态机建模（自动路由到 state-machine）

```
用户：订单退款流程要做测试，订单状态包括待支付/已支付/已取消/退款中/退款成功/退款失败

testing-bundle:
  → 意图判断：状态型需求测试（关键词：状态、退款流程、状态名罗列）
  → 路由到 state-machine-test-engineer
  → 执行五阶段：状态型需求识别→状态机建模→CHECKPOINT→完整性检查→10类场景穷举
  → 输出状态机模型 + 场景清单（含依据类型标注，未说明的退款失败恢复路径标"待确认"）
```

### 示例 8：状态机 + 用例协同（链 5 协同）

```
用户：为订单退款流程设计状态机测试场景，并生成完整测试用例

testing-bundle:
  → 意图判断：混合（状态机 + 用例）
  → 路由到 state-machine-test-engineer 执行状态机建模
  → state-machine 输出状态机模型 + 场景清单（含依据类型标注）

🔴 CHECKPOINT · state-machine 完成：展示状态机模型、场景清单与依据类型，继续已授权的用例生成；关键规则缺口保留待确认。

  → 转交 test-case-engineer 基于场景清单生成完整用例
  → 输出状态机模型 + 场景清单 + 完整测试用例
```

### 示例 9：已有用例准备数据（直接路由到 test-data-generator）

```
用户：按 cases.csv 中已确认的用户组合准备 200 条 JSON 数据，固定矩阵维度，保留用例编号

testing-bundle:
  → 意图判断：已有用例的数据准备，不重新编写用例
  → 路由到 test-data-generator，传递文件、固定维度、数量和规则来源
  → 整理 profile，运行 inspect → generate 与独立校验
  → 交付配置、数据文件、case_ids/combination_id 映射和校验报告
  → 数据校验结果按实际报告填写，系统执行保持 not_run
```

### 示例 10：编写用例 + 准备数据（链 8 协同）

```
用户：根据会员订单需求编写边界与异常用例，再为每个场景生成离线测试数据

testing-bundle:
  → 路由到 test-case-engineer 编写用例，保留业务规则来源和未决事项
  → 披露用例与数据需求，继续已授权的离线文件生成
  → 转交 test-data-generator，保留用例编号、字段关联、场景与验收目标
  → 生成正常/边界数据和单独的异常输入，独立校验后交付文件与报告
  → 未确认的关键规则不补猜；受影响部分保留 incomplete，不声称系统测试通过
```

### 示例 11：前端准备 + 用例编写（链 9 协同）

```
用户：先读这个前端仓库，把「列表支持按状态筛选」需求的入口、账号和数据条件准备好，再写测试用例

testing-bundle:
  → 路由到 frontend-test-preparation，增量更新导航索引并映射本次需求
  → 交付入口、角色/开关条件、数据方案、步骤与检查点，标注代码推断/运行已验证/待确认
  → 缺少环境和账号时标注「运行未验证」，不阻断用例编写
  → 转交 test-case-engineer 基于上述上下文生成用例
  → 输出索引、需求准备记录与完整用例
```

只含「测这个页面」等普通用例信号时不进入链 9，直接路由 test-case-engineer。

### 示例 12：执行已有用例（直接路由到 test-case-executor）

```
用户：把这批已有用例在新环境跑一轮，逐例回填结果和证据，不新增用例

testing-bundle:
  → 意图判断：已有用例 + 执行（交付物=执行记录）
  → 路由到 test-case-executor
  → 逐例执行、保存现场证据并回填；按章程探索时另记发现
  → 输出执行记录、证据缺口与未执行项
```

只评审不执行走 test-case-engineer；执行中发现问题按证据转交，不把执行记录写成正式用例通过。

### 示例 13：评审 → 执行（链 11）

```
用户：先评审这批用例的可执行性，再把可执行的部分跑一轮并回填结果

testing-bundle:
  → 意图判断：评审 + 执行（混合）
  → 按链 11 先路由 test-case-engineer 评审，标出不可执行项与 P0/P1 待确认
  → CHECKPOINT 展示评审结论与可执行范围
  → 转交 test-case-executor 执行可执行范围并回填
  → 输出评审结论 + 执行记录 + 未执行项
```

P0 未澄清或用例不可执行时先修订/保留待确认，不执行问题用例；评审结论与执行记录分开交付。

## 快速上手

1. 确认已安装 9 个可路由能力（test-strategy-engineer / test-case-engineer / frontend-test-preparation / bug-analyzer / performance-test-engineer / state-machine-test-engineer / change-impact-analyzer / test-data-generator / test-case-executor）；评审看板为独立 skill，不在 bundle 路由清单
2. 混合、模糊或明确要求路由的请求触发 testing-bundle；单一意图直接使用对应 Skill
3. bundle 按意图三要素与九路路由决策表判断意图并路由到对应子 skill
4. 混合意图按对应链路执行（11 条链），转交点披露依据并按既有授权继续
5. 子 skill 执行具体任务并输出结果
6. state-machine-test-engineer 可选安装配套 MCP Server 进入增强模式（v0.8.5 协议层 stdio + HTTP 已端到端联调验证，安装后增强模式可用；详见 [state-machine-test-engineer/integrations/quickstart.md](../../state-machine-test-engineer/integrations/quickstart.md)）
7. test-case-engineer 评审模式可选安装配套 review-checker MCP Server 进入增强模式（详见 [review-checker README](https://github.com/liu-YLY/my-skills/blob/main/plugins/testing/mcp-servers/review-checker/README.md)）
8. test-data-generator 无需 MCP；运行依赖与命令见 [运行指南](../../test-data-generator/integrations/quickstart.md)，文件校验通过不代表系统执行通过
