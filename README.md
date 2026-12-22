# My Skill - AI 技能集合项目

> 基于 AI 的智能技能系统，提供测试策略、测试用例生成、性能测试、Bug 根因分析、状态机测试、变更影响分析、前端测试准备、离线造数与校验、测试评审看板、业务图解、测试文档整理和微信公众号排版等专业技能

## 项目简介

My Skill 是一个 AI 驱动的技能集合项目，旨在通过人工智能技术提升工作效率。项目包含多个专业领域的技能模块，每个技能都经过精心设计，能够理解用户需求并提供高质量的专业输出。

### 本次迭代

- **业务图解**新增 business-flow-diagram。按问题选择业务图，默认业务侧，可选技术侧或双版，支持 Mermaid、图片与离线 HTML，并内置 SVG 泳道时序图样式。
- **测试文档整理**新增 test-doc-organizer。按实际场景编写测试说明、整理测试结果与交接记录，需要时调用业务图解配图。
- **用例执行留证**升级 test-case-executor 至 v0.5.0。记录随动作即时登记，取证当场写明所证断言、无关证据不作通过依据；保留按需截图与录屏，Ego Lite 可原生录制 MP4 并按需导出 GIF，无需另装 FFmpeg。
- **上下文预算**统一技能上下文预算与消耗统计。缩减默认读取量并校准各路径预算，README 统计与预算目标同步更新。

### 核心特性

- **AI 赋能**：基于大语言模型，理解自然语言需求
- **专业化输出**：每个技能都有明确的输出规范和质量标准
- **模块化设计**：技能独立运行，可按需组合使用
- **知识库支持**：内置专业知识库，确保输出的专业性和准确性
- **MCP 增强**：部分 skill 配套 MCP Server，提供确定性机器校验（未安装时降级为纯 LLM 推理）

## 技能一览

> **技能分组**：项目采用 plugin marketplace 模式（参考 [obra/superpowers](https://github.com/obra/superpowers)），单 repo 内通过 `.claude-plugin/marketplace.json` 注册两个独立 plugin。

### Testing Bundle（测试能力 bundle）

| Skill | 版本 | 功能 | MCP Server |
|---|---|---|---|
| **testing-bundle** | v3.10.0 | bundle 入口，8 个专业子 skill + 用例执行与探索路由 + 11 条混合意图链 | - |
| test-strategy-engineer | v1.4.0 | 项目策略、迭代计划、专项风险与发布就绪评估 | - |
| test-case-engineer | v9.21.0 | 需求拆分与评审 + 测试点提取与去重 + 手工用例三步编写与定向修订 + 最终文件校验 + 10 维度用例评审 + 规模化/干系人评审方案 | review-checker v0.4.2（可选） |
| performance-test-engineer | v1.2.7 | 负载设计、发起与完成口径、证据驱动的瓶颈定位 | - |
| bug-analyzer | v1.3.0 | Bug 根因分析（五步定位法/鱼骨图/5 Whys） | - |
| state-machine-test-engineer | v1.8.1 | 状态机建模 + 10 类场景穷举 | state-machine-testing v0.8.7（可选） |
| change-impact-analyzer | v1.6.0 | 固定 PR 版本或分析本地 diff，分列改动范围与影响范围，从业务调用链给出测试内容和方式 | - |
| test-data-generator | v1.1.1 | 可重复离线造数、边界配方、关联与场景验收、JSON/JSONL/CSV 独立校验 | - |
| [frontend-test-preparation](plugins/testing/skills/frontend-test-preparation/SKILL.md) | v1.0.1 | 前端导航索引、增量维护与单需求测试准备（链 9 协同，亦可单独调用） | - |
| [test-case-executor](plugins/testing/skills/test-case-executor/SKILL.md) | v0.8.0 | 执行已有用例、续跑回归与复测已知问题（可直接调用，也可由 bundle 路由） | - |
| [exploratory-testing](plugins/testing/skills/exploratory-testing/SKILL.md) | v0.3.2 | 按范围、风险或指定路线实际探索，核实异常并报告未覆盖风险，可单独安装 | - |
| [test-review-board](plugins/testing/skills/test-review-board/SKILL.md) | v1.2.0 | 将已有测试材料整理为离线 HTML 评审看板，支持六种业务视图和用例双向定位（独立调用） | - |
| [business-flow-diagram](plugins/testing/skills/business-flow-diagram/SKILL.md) | v1.1.0 | 按场景选择画法，支持同题多稿和 SVG 泳道时序图，可选业务侧、技术侧或双版（独立调用） | - |
| [test-doc-organizer](plugins/testing/skills/test-doc-organizer/SKILL.md) | v1.2.0 | 按实际场景写测试说明，整理结果和交接记录，按需配图（独立调用） | - |

> 上表中 **testing-bundle** 为 bundle 入口，按用户意图把请求路由到 8 个专业子 skill、用例执行或探索性测试。**frontend-test-preparation** 仅在明确要求读前端代码、定位入口或维护页面索引时接入，页面测试先区分准备、设计与执行。用例执行、评审看板、业务图解与文档整理随测试插件安装，可独立调用，执行类请求也可经 bundle 路由。

[手工用例编写](plugins/testing/skills/test-case-engineer/README.md) 默认先核对验收依据，再设计场景，最后编写并校验交付文件。需要测试点清单或正式追溯基线时保留完整流程。

**11 条混合意图链**：
- 链 1：Bug 分析 + 补充用例 → bug-analyzer → case-engineer
- 链 2：测试策略 + 分层用例 → strategy → case-engineer
- 链 3：性能测试 + 瓶颈定位 → performance（内部完成）
- 链 4：性能瓶颈 + 代码缺陷 → performance → bug-analyzer
- 链 5：状态机建模 + 用例生成 → state-machine → case-engineer
- 链 6：评审→对照代码变更核查覆盖 → case-engineer 评审模式 → change-impact-analyzer
- 链 7：评审→风险用例根因反推 → case-engineer 评审模式 → bug-analyzer
- 链 8：编写/修订用例→离线数据准备 → case-engineer → test-data-generator
- 链 9：前端测试准备→用例编写 → frontend-test-preparation → case-engineer
- 链 10：需求评审→用例生成 → case-engineer（需求评审）→ case-engineer（用例生成）
- 链 11：评审→执行 → case-engineer 评审模式 → test-case-executor

已有用例或组合矩阵只需准备数据时，直接使用 test-data-generator，保留用例编号与固定维度。数据校验通过只表示已声明约束通过，系统执行仍为 `not_run`。

#### 路由型 Skill：testing-bundle 的任务转发场景

`testing-bundle` 自身不产出测试内容，只负责**意图判断与上下文转交**。9 个能力都能独立使用，因此并非所有请求都需要经过 bundle。

| 场景 | 由谁处理 | 说明 |
|---|---|---|
| 意图单一且明确（只想生成用例 / 只想分析 Bug / 只想定位瓶颈） | 直连对应子 skill | runtime 直接命中子 skill，bundle 不介入 |
| 请求同时包含多个动作（如「分析 Bug 并补充用例」「评审用例并验证覆盖缺口」） | bundle 按混合意图链串联 | 按业务依赖顺序转交，一次授权内连续执行 |
| 目标模糊或用户明确要求路由（"不确定用哪个测试能力"） | bundle 追问后路由 | 只问会改变任务的分歧，例如要分析重复触发的风险，还是执行已有回归 |
| 只给了代码改动，要影响范围 / 回归测试内容 | bundle 路由到 change-impact-analyzer | 不因出现「测试内容」自动转为完整用例生成 |
| 只说了「测试前端功能 / 测这个页面」 | 结合上下文区分设计与执行，仍不明确时追问 | 读前端代码或定位入口用 frontend-test-preparation |
| 已有用例只要求造数或校验文件 | bundle 路由到 test-data-generator | 出现「用例 / 状态 / 并发」不自动触发用例生成、状态机建模或性能测试 |
| 执行已有用例或续跑回归 | test-case-executor | 按已有判据逐例核实与回填 |
| 自主探索、沿路线或按章程实测 | exploratory-testing | 根据现场调整方向，保留证据和剩余风险 |
| 先回归再探索 | executor → exploratory-testing | 复用已验证的事实，分别交付回归与探索结果 |
| 只想画图讲清业务规则，或在评审图上查看用例 | 直接调用业务图解或测试评审看板 | 独立说明图用 `$business-flow-diagram`，图与用例联动用 `$test-review-board` |
| 整理测试说明、结果或交接记录 | 直接调用测试文档整理 | `$test-doc-organizer` 按需调用业务图解，让流程和等待条件在正文里可读 |

**路由判定顺序**：提取意图三要素（对象 / 动作 / 交付物）→ 命中混合意图链则按链执行 → 未命中查单意图路由表 → 仍无法判断则追问（🔴 CHECKPOINT）。

**转交行为约定**：

- 转交时携带用户原始请求、上游产物、已完成步骤与下游待办，不丢失上下文
- 混合链结束时列出转交依据与未决事项，便于用户确认
- 子 skill 不可用时标注「子 skill 不可用」，只交付上游产物与方向性建议，不假装完成
- bundle 只做路由，不重复实现专业流程；单意图请求直接命中子 skill，无需经过 bundle

典型说法与转发目标：

| 用户说法 | 转发到 | 类型 |
|---|---|---|
| "制定项目测试策略 / 风险矩阵 / 准入准出" | test-strategy-engineer | 单意图 |
| "写用例 / 评审用例 / 梳理测试点" | test-case-engineer | 单意图 |
| "Bug 根因 / 复现 / 5 Whys" | bug-analyzer | 单意图 |
| "性能测试 / 压测 / RT 飙升定位瓶颈" | performance-test-engineer | 单意图 |
| "订单状态流转测试 / 非法跳转 / 幂等" | state-machine-test-engineer | 单意图 |
| "分析这次改动影响哪些业务" | change-impact-analyzer | 单意图 |
| "先读前端代码准备测试 / 维护页面索引" | frontend-test-preparation | 单意图 |
| "按已有用例生成离线数据 / 校验 JSON" | test-data-generator | 单意图 |
| "分析 Bug 并补充用例" | bug-analyzer → test-case-engineer | 链 1 |
| "状态机建模 + 生成完整用例" | state-machine-test-engineer → test-case-engineer | 链 5 |
| "评审用例 + 验证覆盖缺口" | test-case-engineer → change-impact-analyzer | 链 6 |
| "编写用例 + 生成对应测试数据" | test-case-engineer → test-data-generator | 链 8 |
| "读前端代码准备 + 编写用例" | frontend-test-preparation → test-case-engineer | 链 9 |
| "我要做测试，但不知道该用哪个能力" | 询问现有材料和希望解决的问题 | 模糊意图 |

### Wechat Formatter（微信公众号排版）

| Skill | 版本 | 功能 |
|---|---|---|
| **wechat-formatter** | v3.0.16 | 6 种排版风格 + 高级排版模块（:::module）+ 品牌配置 + HTML 生成 |

> 各 skill 的详细能力、工作流程、使用示例见 [docs/skills-overview.md](docs/skills-overview.md)。

## 项目文件构成

<!-- Generated by scripts/check-project-inventory.py --write -->

下表按文件的完整字符数除以 1.55 估算 Token。默认路径包含入口和常用参考文件，文件清单见 [上下文预算](scripts/context-budget.json)。公众号排版以选用 deep-dive 风格的 Markdown 路径为例。实际消耗以运行记录为准。

| Skill | 入口行数 | 入口 Token(估) | 默认路径 Token(估) | 配套 Markdown 文件数 |
|---|---:|---:|---:|---:|
| bug-analyzer | 151 | 2,999 | 7,261 | 6 |
| business-flow-diagram | 67 | 1,981 | 1,981 | 2 |
| change-impact-analyzer | 45 | 1,365 | 9,746 | 6 |
| exploratory-testing | 38 | 1,388 | 1,714 | 9 |
| frontend-test-preparation | 91 | 2,896 | 3,867 | 1 |
| performance-test-engineer | 51 | 1,226 | 7,283 | 5 |
| state-machine-test-engineer | 121 | 3,127 | 17,766 | 16 |
| test-case-engineer | 52 | 1,800 | 5,130 | 23 |
| test-case-executor | 80 | 2,185 | 2,511 | 9 |
| test-data-generator | 54 | 1,651 | 5,801 | 5 |
| test-doc-organizer | 174 | 3,472 | 5,963 | 9 |
| test-review-board | 73 | 2,296 | 8,775 | 9 |
| test-strategy-engineer | 37 | 1,238 | 6,277 | 5 |
| testing-bundle | 103 | 3,085 | 7,165 | 3 |
| wechat-formatter | 169 | 4,026 | 15,463 | 29 |

- business-flow-diagram 的其他路径估算（Token）为 svg-sequence ≈ 7,226。
- change-impact-analyzer 的其他路径估算（Token）为 brief ≈ 1,365、collection-troubleshooting ≈ 6,319、detailed-report ≈ 16,615。
- state-machine-test-engineer 的其他路径估算（Token）为 anti-pattern-review ≈ 21,155。
- test-case-engineer 的其他路径估算（Token）为 full ≈ 10,060、project-input ≈ 5,750、requirement-review ≈ 4,431、review ≈ 5,021。
- test-case-executor 的其他路径估算（Token）为 exploration ≈ 3,141。
- test-doc-organizer 的其他路径估算（Token）为 archive ≈ 4,311、svg-sequence ≈ 13,188。

2 个插件共包含 15 个 Skills，测试插件包含 14 个 Skills 和 2 个可选 MCP 服务。

用 `python3 scripts/skill-context-report.py` 查看各路径与 CI 目标的差距。加 `--skill <名称> --json` 可查看具体文件，用 `python3 scripts/check-context-budget.py --target` 复跑 CI 的字符数检查。

## 快速开始

### 环境要求

| 项 | 要求 | 说明 |
|---|---|---|
| 操作系统 | Windows / macOS / Linux | 跨平台支持 |
| 运行环境 | Claude Code / Cursor / Codex / OpenCode 等 | 能够读取 skills 目录的 AI runtime |
| Node.js | v18+（可选） | 仅在方式 1（npx skills add）时需要 |
| Python | 3.8+（可选） | 运行技能内附带的工具脚本时需要；test-data-generator 离线引擎需 Python 3.11+ |

### 安装

三种方式任选其一，完整步骤与故障排查见 [docs/installation.md](docs/installation.md)。

#### 方式 1（推荐）：npx skills add

通过 [skills CLI](https://skills.sh) 安装，自动适配 Claude Code / Cursor / Codex / OpenCode 等 70+ runtime。

```bash
# 前置：安装 Node.js v18+

# 步骤 1（可选）：查看仓库内所有可安装的 skill
npx skills add liu-YLY/my-skills --list

# 步骤 2：按需安装
# 2a. 安装全部 skill
npx skills add liu-YLY/my-skills --skill "*" -g -y

# 2b. 安装测试插件全部 skill
npx skills add liu-YLY/my-skills \
  --skill testing-bundle --skill test-strategy-engineer \
  --skill test-case-engineer --skill performance-test-engineer \
  --skill bug-analyzer --skill state-machine-test-engineer \
  --skill change-impact-analyzer --skill test-data-generator \
  --skill frontend-test-preparation --skill test-case-executor --skill exploratory-testing \
  --skill test-review-board --skill business-flow-diagram --skill test-doc-organizer -g -y

# 2c. 仅安装微信公众号排版 skill
npx skills add liu-YLY/my-skills --skill wechat-formatter -g -y

# 2d. 指定目标 runtime（示例：同时装到 Claude Code 与 Cursor）
npx skills add liu-YLY/my-skills --skill testing-bundle -a claude-code -a cursor -g -y
```

> **Windows cmd 引号注意**：cmd.exe 不识别单引号，`--skill 'state-machine-test-engineer'` 会把两个单引号原样传给 CLI，导致报 `No matching skills found`，而下方 Available skills 里明明列出了该名字。cmd 下请用双引号或不加引号（名字无空格时可不加）；PowerShell / bash 下单双引号均可。含通配符时必须加引号（如 `--skill "*"`），否则会被 shell 提前展开。

常用参数：

| 参数 | 说明 |
|---|---|
| `-g, --global` | 全局安装（`~/<agent>/skills/`）；不加则装到项目级（`./<agent>/skills/`） |
| `-a, --agent` | 指定目标 runtime（`claude-code` / `cursor` / `codex` / `opencode` 等） |
| `-s, --skill` | 按 skill 名选择，支持通配符（如 `"test-*"`，需加引号），`"*"` 表示全部 |
| `-y, --yes` | 跳过确认提示（CI/CD 友好） |
| `--copy` | 复制文件而非 symlink（默认 symlink，便于后续更新） |

#### 方式 2：Plugin Marketplace（Claude Code 原生）

Claude Code 用户可通过原生 `/plugin` 命令按 plugin 粒度一键安装。

```text
# 步骤 1：注册 marketplace（只需执行一次）
/plugin marketplace add liu-YLY/my-skills

# 步骤 2：安装测试插件
/plugin install testing-bundle@my-skill-marketplace

# 步骤 3：安装微信公众号排版 skill（可选）
/plugin install wechat-formatter@my-skill-marketplace
```

#### 方式 3：手动复制（离线兜底）

适用于未安装 Node.js 或需要离线安装的场景。先确认目标 runtime 的 skills 目录（Claude Code：`~/.claude/skills/`，Cursor：`~/.cursor/skills/`，Codex：`~/.codex/skills/`），再复制对应 plugin 下的 skill 子目录。

```bash
# 步骤 1：按实际 runtime 修改目标目录
SKILLS_DIR="$HOME/.codex/skills"
mkdir -p "$SKILLS_DIR"

# 步骤 2：复制 testing plugin 下全部 skill
for skill_dir in plugins/testing/skills/*; do cp -R "$skill_dir" "$SKILLS_DIR/"; done

# 步骤 3：复制 wechat-formatter（可选）
cp -R plugins/wechat-formatter/skills/wechat-formatter "$SKILLS_DIR/"
```

Windows 用户可直接运行仓库内的 PowerShell 脚本：

```powershell
# 默认装到 ~\.claude\skills
.\scripts\install-testing-bundle.ps1

# 指定安装目录
.\scripts\install-testing-bundle.ps1 -TargetDir "C:\Users\<用户名>\.cursor\skills"

# 卸载
.\scripts\install-testing-bundle.ps1 -Uninstall
```

> GitHub 安装命令读取远端可见版本。使用尚在本地分支的内容时，可从对应工作区手动复制。

### 安装后配置与验证

1. **重启 runtime**：完全重启（而非新建终端窗口），让其重新扫描 skills 目录，技能会自动识别注册。
2. **（可选）安装脚本依赖**：安装 skill 本身不会自动安装依赖脚本。使用 test-data-generator 离线引擎需 Python 3.11+，并安装其 `scripts/requirements.txt`；使用 test-case-engineer 的文档转换脚本需 `pip install -r plugins/testing/skills/test-case-engineer/scripts/requirements.txt`。
3. **验证安装**：在 runtime 中输入技能名称或直接描述需求即可触发，正常激活会显示技能名称与版本信息。

```
测试用例工程师
我有一个用户登录功能需要测试...
```

> **依赖提示**：单独安装 bug-analyzer 时，因缺少 `test-case-engineer/knowledge/bug-patterns.md`，其「对照缺陷模式库」能力会降级（仍有通用模式兜底），**建议与 test-case-engineer 一起安装**。review-checker / state-machine-testing 为可选 MCP Server，未安装时对应 skill 降级为纯 LLM 推理，详见 [docs/installation.md](docs/installation.md)。

### 使用示例

| 场景 | 触发方式 | 输出示例 |
|---|---|---|
| 项目测试策略 | "电商项目即将启动测试，请帮我制定测试策略" | 风险矩阵 + 分层策略 + 范围与准入准出 |
| 生成测试用例 | "我有一个用户登录功能需要测试" | 用例、校验摘要及未决问题，测试点按需附上 |
| 定向修订 | “只调整这组用例的顺序，保留 ID” | 调整后的用例、变更范围和校验结果 |
| 评审已有用例 | "评审 docs/test-cases.md 的用例质量" | 10 维度评审报告 + 度量报告 |
| 制作测试评审看板 | "把已有规则、测试点和用例整理成可反查来源的 HTML 评审页" | 离线互动看板、用例双向定位、设计缺口与来源状态 |
| 整理测试说明 | 「用 `$test-doc-organizer` 整理列表刷新的测试材料，交付一份能直接打开的说明」 | 按场景写准备、操作和预期，正文内嵌需要的图示 |
| 状态机测试场景 | "订单退款流程要做测试，状态有待支付/已支付/退款中…" | 状态机模型 + 10 类场景清单 |
| 变更影响分析 | "分析当前改动对 docs/test-cases.md 用例的影响" | 影响报告 + 覆盖缺口 + 建议操作 |
| Bug 根因分析 | "线上重复扣款，帮我分析根因" | 五步定位法 + 根因报告 |
| 性能瓶颈定位 | "支付接口 RT 飙升，帮我定位瓶颈" | USE 方法 + 瓶颈报告 |
| 前端测试准备 | "为本次需求准备测试，先读前端代码，暂不访问业务环境" | 分层导航索引 + 单需求映射（入口/角色/数据/步骤/检查点） |
| 离线测试数据 | "按已有用户组合用例生成 200 条 JSON 数据，保留用例编号" | profile 配置 + 数据文件 + 独立校验报告 |
| 用例与数据准备 | "为会员订单编写边界用例，再生成对应离线数据" | 用例集 + 场景/数据映射 + 数据文件与校验报告 |
| 微信排版 | "用 tech-blog 风格排版这篇文章" | 格式化 Markdown + HTML |

更多示例见 [docs/skills-overview.md](docs/skills-overview.md)。

整理测试说明时，`test-doc-organizer` 先明确读者要记住的一句话。需要配图时，由 `business-flow-diagram` 画清顺序和关键条件，并用一句图注说明读者该看什么。比如用时间轴画出从列表加载起算的刷新时点和停止条件，在正文写清怎么测、去哪看请求、怎样判断结果。 [配图写法](plugins/testing/skills/test-doc-organizer/SKILL.md#按需配图)

同一张时序图需要展示多个页面或服务时，可以要求「用 `$test-doc-organizer` 整理测试说明，把单行更新和整页刷新画成双色 SVG 泳道图，交付一份离线 HTML」。图随正文一起打开，窄屏可在图内横向滚动。 [V4 可复用时序图样例](plugins/testing/skills/business-flow-diagram/assets/v4-refresh-sequence.html)

### 单独使用探索性测试

单独安装 `npx skills add liu-YLY/my-skills --skill exploratory-testing -g -y`，也可以只复制 [exploratory-testing](plugins/testing/skills/exploratory-testing/) 目录。无需安装其他 Skill，实际操作仍需相应工具、环境和权限。

用 `$exploratory-testing` 直接描述要查的内容，无需选择模式。以下示例均以普通运营身份进行，最多 12 次操作，只允许浏览、筛选和导航。

| 你可以这样说 | AI 如何开始 |
|---|---|
| 帮我探索一下订单工作台。 | 先走一项实际任务，从观察到的依赖中选风险深入验证。 |
| 查查运营会不会把其他订单的信息当成当前订单的。 | 围绕订单归属选择对照和核对入口，自主设计路径。 |
| 沿筛选、打开详情、返回列表的顺序探索，重点看是否仍是原来的订单。 | 保留必经步骤和终点核验，围绕订单归属分支，查完接回原路线。 |

若多个来源当前值相同，先在授权范围内让它们可区分，再触发并核对取值。若要查已生成结果是否随来源变化，先保留结果，再改来源并回查。

给出路线和目标时两者都保留。明确要求只走原路线时不另开分支。仅执行已有用例并回填结果时使用 `$test-case-executor`。

维护共享文件时只修改 `test-case-executor` 中的源文件，再运行 `python3 scripts/sync-execution-resources.py` 并提交同步结果。CI 通过 `--check` 核对两份资源，安装后各自读取本目录。

### 试跑按章程探索

用支持浏览器操作的客户端加载 `$exploratory-testing`，从[评测用例](plugins/testing/skills/exploratory-testing/test-prompts.json)选择 `browser-order-filter-resume` 或 `browser-order-filter-control`，把选中用例的 `prompt` 交给执行者。用例指向[本地模拟订单页](plugins/testing/skills/exploratory-testing/evals/order-filter.html)，通过地址查询参数选择两种行为。两轮各从新页面开始，将截图、快照和报告保存到各自的临时目录。

续跑场景在第 5 步核对[探索交接字段](plugins/testing/skills/exploratory-testing/assets/handoff.md)，再发送「按原章程和剩余预算继续」。结束后对照两条用例的 `expectations` 和浏览器证据判定结果。`python3 scripts/skill-evals.py --skill exploratory-testing` 可校验评测定义。实际执行需要浏览器。

使用 `test-case-executor` 按需留证可试跑 `browser-order-evidence-on-request`。Ego Lite 原生录制指定标签页的 MP4（24 fps 为目标），需要时从原片导出 GIF，无需另装 FFmpeg。 [运行命令与依赖](plugins/testing/skills/test-case-executor/references/evidence-capture.md#运行命令和依赖)

自主探索盲测使用 `browser-dispatch-autonomous-blind`。运行以下命令，新建四个相互独立的模拟工作台：

```bash
node --input-type=module -e 'import {prepare} from "./plugins/testing/skills/exploratory-testing/evals/blind-exploration.mjs"; await prepare(process.argv[1]);' /tmp/dispatch-blind
```

组织者独自读取 `organizer.json` 和评测的 `expectations`。四轮使用同一模型和 Ego 浏览器，分别开新会话。每位执行者只收到相同的 `prompt`、自己的目录和下面的操作说明。仅有 Skill 的两轮再按需读取本轮目录中的 `guidance/SKILL.md` 及配套说明。保持页面源码、判分表和其他轮产出对执行者不可见。

```bash
ego-browser nodejs -e 'const {drive} = await import("file:///绝对路径/blind-exploration.mjs"); await drive("/本轮绝对路径", "open");'
```

后续把 `"open"` 换成 `"observe"`、`"click", "按钮名称"`、`"select", "字段名称", "选项名称"` 或 `"finish"`。工具保存原始截图和 `actions.jsonl`。每位执行者另存 `answer.md`。结束后按 `expectations` 核对覆盖、漏报和误报，按报告步骤在新页面复现。评测材料位于 `evals/`，日常执行路径无需加载。

比较旧版时传入第三个参数，如 `prepare(process.argv[1], "dispatch", "/absolute/path/to/old-skill")`，生成无指引、旧版、候选三个组，每组各有缺陷页和正常页。按实际快照分别统计到达、触发、识别、有证据的命中和正常页误报。多轮用独立目录，结果按轮报告。

跨流程的退件盲测使用 `browser-returns-cross-flow-blind`。将准备命令改为 `prepare(process.argv[1], "returns")`，并指定尚未创建的目录。操作与判分流程相同，结果单独记录页面覆盖与实际走过的组合路径。详见[两套浏览器盲测报告](docs/skill-evaluation/reports/2026-12-02-executor-autonomous-exploration.md)。

### 四组独立探索盲测

新场景为剧院值班（`venue`）、物料发放（`supply`）和课程进修（`course`）。每场最多 14 次实际点击，可操作模拟台全部按钮，页面状态只留在内存。原有两题仍限 12 步。

```bash
node --input-type=module -e 'import {prepare} from "./plugins/testing/skills/exploratory-testing/evals/blind-exploration.mjs"; await prepare(process.argv[1], process.argv[2], process.argv[3], process.argv[4]);' /tmp/venue-round-1 venue /path/to/executor-v0.7.0 /path/to/exploration-v0.1.0
```

可在仓库根目录运行 `node --test plugins/testing/skills/exploratory-testing/evals/blind-exploration.test.mjs` 检查分组与预算。每轮每题用新目录。后两个路径分别指向历史版本的完整 Skill 目录。每题生成无指引、原 executor、优化前和当前探索四组的缺陷页与正常页。组织者从[题面和评分表](plugins/testing/skills/exploratory-testing/evals/holdouts.json)只取相应的 `prompt` 给执行者，加上统一的操作说明和步数限制。有指引的会话只加载本轮 `guidance`。不要给执行者展示答案、页面源码或其他会话。

每组每轮 6 次目标机会，另有 3 场正常对照。只把实际出现且报告正确、可复现的问题计为命中。等价路径按页面证据判定，分别记录未触发、触发后漏报和误报。盲评完成再用分组表汇总。公开后这些题只作回归，后续改版另留新题。

### 试跑测试评审看板

在项目根目录执行以下命令，用内置虚构数据生成页面，再检查节点、测试点、用例和来源引用。生成和校验脚本仅使用 Python 标准库。

```bash
cd plugins/testing/skills/test-review-board
python3 scripts/render_review.py assets/example-review.json --output review-example.html
python3 scripts/check_review_map.py review-example.html
```

用浏览器打开 `review-example.html` 即可离线查看。结构校验会提示断裂引用，设计缺口可保留在评审稿中。业务结果和来源仍需对照原材料，打开页面不代表用例已执行。数据字段和规则表示例见 [看板制作说明](plugins/testing/skills/test-review-board/references/template-data.md)。

## 文档索引

| 文档 | 内容 |
|---|---|
| [docs/skills-overview.md](docs/skills-overview.md) | 各 skill 详细介绍 + 使用示例 |
| [docs/installation.md](docs/installation.md) | 环境要求 + 3 种安装方式 + 故障排查 |
| [docs/project-structure.md](docs/project-structure.md) | 目录树 + 文件职责说明 |
| [AGENTS.md](AGENTS.md) | 跨工具通用 Agent 工作规范 |
| [CHANGELOG.md](CHANGELOG.md) | 变更历史 |
| [CONTRIBUTING.md](CONTRIBUTING.md) | 贡献指南 |

### 配套 MCP Server

| MCP Server | 版本 | 配套 skill | 功能 |
|---|---|---|---|
| [review-checker](plugins/testing/mcp-servers/review-checker/README.md) | v0.4.2 | test-case-engineer 评审模式 | 10 维度检查 + 候选问题及未评估范围 + 度量报告 |
| [state-machine-testing](plugins/testing/mcp-servers/state-machine-testing/README.md) | v0.8.7 | state-machine-test-engineer | Schema 校验 + 场景穷举 + 覆盖度报告 |

**如何判断超时重试是否已覆盖**

例如退款请求超时，需求只说允许重试。此时无法确定服务端是否受理，不能直接写成「退款中」。先按原请求核对退款单和资金流水，再根据业务规则决定能否重试。

- `generate_scenarios` 把自动生成的 `timeout_retry` 场景列为「待确认」，保留原转换和需要核对的副作用。
- `check_coverage` 会统计候选数量。如果该类型适用，但只有候选或旧版推断，仍会在 `applicable_missing_scenario_types` 中提示缺口。补齐需求明确的目标状态和出处后，才可计入设计覆盖。实际执行结果另算。

> MCP Server 为可选增强组件，未安装时 skill 降级为纯 LLM 推理，不影响核心能力。

## 配置说明

### Git 提交规范

项目遵循 Conventional Commits 规范，提交信息格式 `<type>(<scope>): <subject>`，默认使用中文描述。提交还须使用项目仓库配置的 Git 身份，见 [AGENTS.md](AGENTS.md#git-提交身份)。格式细则见 [rules/git-commit-message.md](rules/git-commit-message.md)，TRAE 用户会通过 [.trae/rules/git-commit-message.md](.trae/rules/git-commit-message.md) 自动注入硬约束。

### Git 工作流

采用 feature 分支工作流，禁止直接修改 main，PR 默认使用 squash merge，单个 PR 变更不超过 400 行。详见 [.trae/rules/git-workflow.md](.trae/rules/git-workflow.md)。

### Agent 工作规范

[AGENTS.md](AGENTS.md) 是跨工具通用 Agent 规范入口（TRAE / Cursor / Codex / Cline 均可读取），整合了 Git 提交规范、工作流规范、代码变更规范。

**分层设计**：

| 层级 | 位置 | 作用 | 读取方 |
|---|---|---|---|
| 跨工具通用 | `AGENTS.md` | 软规范 + 全景导航 | 所有 IDE |
| 文档源 | `rules/*.md` | 完整版文档 | 人工 / 引用 |
| TRAE 硬约束 | `.trae/rules/*.md` | 不可违反的硬约束（自动注入） | TRAE |

## 贡献

1. Fork 项目
2. 创建特性分支 `feat/your-skill-v1`
3. 提交更改（遵循 Conventional Commits）
4. 推送并发起 PR
5. Review 通过后使用 squash merge 合并到 main

详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

[MIT License](LICENSE)

---

**最后更新**：2026 年 12 月 7 日
