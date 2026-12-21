# Changelog

本文件记录 my-skill 项目的所有重要变更。

格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [2026-09-15] - Skills 业务规则修正

- testing-bundle 3.2.0、test-case-engineer 9.0.0：新用例围绕业务目标组织，取消机械步骤／结果配对。
- 两个 MCP 0.3.0：候选问题不扣分、已确认 P0 否决评级、未评估范围显式输出；状态机按守卫及目标准确计算覆盖。
- wechat-formatter 3.0.1：标题转义、正文白名单净化、所有节点样式过滤。
- 补齐 7 个测试 Skills 安装资源与功能 CI，调整诊断／路由／影响／性能流程，统一知识来源优先级。
- 历史用例与旧评测报告保持原样，已安装个人 Skills 不自动覆盖；验证和模型对照结果见[本次交付报告](docs/skill-evaluation/2026-09-15-business-rules.md)。

## [Unreleased]

### Fixed
- state-machine-test-engineer v1.8.1 与 state-machine-testing v0.8.7 修正超时后沿用正常目标的问题。待确认候选和历史推断保留计数，不能填补覆盖缺口。

### Added
- test-case-engineer v9.21.0 精简手工用例编写流程，保留正式追溯和独立评审，按最终文件核对格式与解析条数。
- state-machine-test-engineer v1.8.0 与 state-machine-testing v0.8.6 支持非回调的重复操作候选，未定结果不算覆盖。test-review-board v1.2.0 校验待删除标记，定位缺少有效用例的分支。
- test-case-executor v0.7.0 续跑按断言核对版本和证据，区分改号、拆分、合并、删除后的历史结果与本轮新增执行。
- bug-analyzer v1.3.0 对照同一事件的证据核查候选原因，区分反馈频率、实际复现和未验证事项。
- testing-bundle v3.9.0 按交付目标和证据安排评审、执行、发布评估与汇报，修正性能诊断顺序。
- test-case-engineer v9.20.0 逐项核对用例能否发现错误结果，复查删改后的覆盖变化，分别报告样本和未评范围。review-checker v0.4.2 将缺省测试点编号列为候选，错误引用仍报 P0。
- test-strategy-engineer v1.4.0 支持调整迭代范围和评估发布就绪度。风险按失败后果和依据排序，准入准出遵循项目确认的条件。
- test-case-engineer v9.19.0 按独立风险拆分和合并测试点，按需覆盖多处边界。测试点校验按明确引用核对安排，单列裁剪项，不再按 P0 比例判错。
- test-case-engineer v9.18.0 支持单独分析需求，按业务流程拆分规则并回查来源，区分验收要求、实现现状和待确认项。
- 测试评审看板支持按秒比例展示时间和并排核对新旧规则。用例执行按断言标明证据来自哪里，测试文档按读者和实际验证范围归纳结果。
- business-flow-diagram v1.1.0 增加八种画法和三张可编辑的订阅示例，支持同题多稿，按使用场景选择构图。
- test-case-executor 升级到 v0.5.0：记录时机——开始执行、取得证据、判定完成、恢复夹具或变更账号状态时当场登记，执行记录模板拆为即时层与汇总层，批量执行要求子执行者即时追加到指定记录位置，按章程探索补「未登记不继续下一步」硬约束；证据登记须写明所证明的用例、分组与断言，无法对应本例必要断言的证据不作为通过依据；新增 skill 级 CHANGELOG 与记录时机评测用例；exploration 上下文预算由 4,800 上调至 4,900
- 评测方法论升级到 v1.5：新增 §13「归因判定」，把「制品评分」与「净效应」拆成两个独立维度——四层测试模型（L1 制品 / L2 触发 / L3 执行 / L4 归因）、A/A 噪声基线升为前置条件（两次判定一致率 <70% 时停止判定）、配对设计五条硬要求（同题 / 同模型参数 / 去标识 / judge 换族 / 原始产物落盘）、符号检验样本量门槛（N=10→9 胜、20→15、30→21、50→33），据此确立「小样本可靠否决、不可靠确认」的不对称性（N<20 只用于止损，声称有效需 N≥30）、P/N/X/? 四档结论（显式区分「未证实」与「消极」）、净效应四象限与四种失效形态（积极 / 侥幸 / 过度约束 / 劫持 / 静默失效）的可观测信号、成本硬指标与成本倒挂判定；`scoring-template.md` 同步新增「净效应判定」段及 judge 族系、A/A 一致率两项元信息
- 新增 `docs/skill-evaluation/README.md`：评测档案的唯一入口，按证据强度（强 / 中 / 弱）标注全部历史批次与 27 份报告，明确 v1–v5 套件仅为复现历史报告而保留、现行冻结版本为 v6，并写入四条维护约定（历史不改写 / 新报告四项必填 / 档位表述纪律 / 新增文件必须登记）
- test-case-engineer 升级到 v9.14.0：需求范围纪律——新增 `knowledge/scope-discipline.md`，把「需求焦点三档（焦点/回归/范围外）+ 范围闸门三问（需求依据/变更影响/失败归属）」写成生成流程的必经步骤，明确服务故障类（断网/5xx/超时/依赖不可用）、边界值膨胀（每字段只取一组三点）、非重点内容展开三类用例默认不写及各自准入条件，并给出描述深度分级（焦点写完整、回归只冒烟）与裁剪说明写法；阶段 1 需求理解模板新增「本次变更焦点/不在本次范围」，阶段 2 缺陷模式对照由「必须补点」改为按适用性补点（容错类需需求要求）、7 维度收紧边界与容错口径，阶段 3/4 自检新增范围三项；可读性侧新增「说人话」——测试黑话与实现词替换表（等价类/边界值/幂等/链路/埋点等）、套话与元语言改写、业务背景一句话，`readability.md` 附整条繁琐→清爽对照；`anti-patterns.md` 增范围与相关性反模式 6 条、`review-rubric.md` 增 J9 `SCOPE_RELEVANCE`（越界用例、未声明依据的故障场景、非焦点展开、边界重复取点）并划清与 J2 覆盖度的边界，评审 agent 与脚本输出的 J 规则清单同步至 9 条；脚本增 `BIZ_CONTEXT_LEN`（业务背景 >40 字 warning，配套 2 项回归测试）；评测集增 4 条用例（仅改文案的小需求、明确阈值、需求要求降级、黑话改写）；同步修正 testing-bundle 3.5.2→3.6.0 的版本漂移（SKILL.md/README/marketplace 与 plugin.json 不一致）
- test-case-engineer 升级到 v9.13.0、testing-bundle 升级到 v3.6.0：确定性规则脚本化——新增 `scripts/validate_cases.py`（28 条 D 类规则：ID 格式/唯一/序号、必填字段、优先级与类型枚举、模糊词与业务术语白名单、占位话术、句长、标题前缀、Tag 格式、步骤动词、编排置末尾、用例数预算）及 14 项回归测试；阶段 4 机器校验改为交付闸门，有 error 禁止交付、快速模式不得跳过；输出末尾显式列出未覆盖的 J 类规则，避免「0 error」被误读为「质量达标」；阶段 4 自检清单由 26 项重构为 15 项单判定点 J 类检查；规则边界补强（`验证码` 等业务词不受标题前缀规则约束、业务术语白名单入规、紧凑表格列结构要求）；统一「40 字」表述、合并标题与业务背景互斥规则对照、模糊词清单收口至单一权威源。真实样本 38 文件 / 336 条用例检出 10 error、30 warning，5 个文件存在阻断性问题；新增 `knowledge/review-rubric.md`（J1–J8 语义评审标准：可判定性 / 覆盖度 / 术语一致 / 步骤可执行 / 预期对应 / 粒度 / 优先级依据 / 追溯）与 `agents/test-case-reviewer.md`（独立上下文评审 agent，只读产物不看生成过程，每条判定必须引用原文，不输出总分），阶段 4 增加按需语义闸门；agent 定义兼容 WorkBuddy 与 Claude Code，Codex 等无 subagent 机制的客户端用 `codex exec` 独立进程降级
- test-case-engineer v9.13.0 补充（真实工作验证）：新增 `scripts/check_coverage.py` 诊断解析覆盖率；`validate_cases.py` 增加 `FILE_FORMAT` 规则与 `--mode` 参数（auto/generate/review），评审型产出的报告正文不再被误判为用例格式违规；修复「格式不合规则整份文件被静默跳过」的漏检。明确生成型产出禁止用整表罗列用例——`core.md` 阶段 3 输出描述、`SKILL.md` 输出约束、`writing-rules.md` 紧凑表格边界、`anti-patterns.md` 输出格式反例四处同步。校准过程：初版报 12 个格式异常，逐一核对后 10 个为评审型任务（产出即评审报告，用表格罗列被评审用例属正确做法）、1 个为文字报告、1 个为孤立坏版本（case-39-v2，其前后版本均合规）；**生成型任务未见系统性格式漂移**，上一版「24% 产出未被校验」的结论已撤回
- test-case-engineer 升级到 v9.12.0：评测集与断言一致性收口——`writing-rules.md` 新增「需求未给文案/数值/错误码时不写『待补充』占位，改用可观察结构化事实作预期并在『原文问题清单』标注缺失」；#39/#32 的「关键检查点」断言改为「若设则就近写、未设则业务结果须完整可判定」，#35 用例数软预算对齐「超出写明理由」；评测集为 11 条评审类 case 内嵌真实用例消除缺料。独立 judge（GLM 5.3 Flash）完整对照 42 task：with_skill 82.6% vs no_skill 47.5%（方向性观察，非质量结论），详见 `docs/skill-evaluation/reports/2026-11-03-eval-fix-suite-gaps.md`
- test-case-engineer 升级到 v9.11.0：四目标评测与精简约束——评测集新增 8 条可判定用例并修正 CHECKPOINT 漂移；阶段 4 接入 review-checker 三模式机器校验约定；7 维度改按风险裁剪并新增「裁剪说明」列；新增用例集三档软预算（8/15/25）与输出前去重；覆盖率合格线由 80% 改为 100% 或显式未覆盖原因。模型行为评测未执行，三份阶段报告均为 dry_run，详见 `docs/skill-evaluation/reports/2026-11-01-test-case-quality-delivery.md`
- testing-bundle 升级到 v3.5.2、review-checker MCP 升级到 v0.4.0：字段规范接入可读性校验（单句 >40 字、动词混用、标题以「验证/测试」开头，均为 P2 候选）；随 test-case-engineer 9.10.0 同步可读性规范，路由行为不变
- test-case-engineer 升级到 v9.10.0：可读性闭环——易读性细则外迁 `knowledge/readability.md`，`writing-rules.md` 由 458 行回落至 378 行；评审「字段规范」纳入 4 项可读性检查（标题可定位、长句、术语一致、结构就近，统一 P2 提示）；阶段 4 自检与 Prompt 第 7 条同步；效率报告新增 4 个可读性观察指标（标题可定位率、长句占比、填充步骤占比、术语不一致处数，不设达标线）
- test-case-engineer 升级到 v9.9.0：补齐可读性专项后半部分——信息归属表（业务背景/前置/步骤/结果/后置各写一处）与认知负荷约束（单步一个决策点、字段 ≤5、步骤 ≤7、单组主数据、失败定位）；新增术语与用词一致（9 类动词首选、对象称呼、术语解释、环境/版本写法）；新增用例独立性、状态变更验证与实现细节边界，各配正反例
- test-case-engineer 升级到 v9.8.0：新增人类易读性规范——句式层（逗号构件 ≤20 字目标、>40 字必须改写、单条步骤/预期 ≤100 字、一句一动作、动词直用、主动语态、修饰不超两层、术语密度与指代规则、标点数字统一）与结构层（字段固定顺序、标题/步骤/预期首词规则、检查点就近、步骤 >7 分块、正文 ≤300 字、表格仅用于同构对比）；writing-examples 新增同信息难读/易读完整对照；anti-patterns 新增整段替代步骤、单步多决策点、多层嵌套 3 条反例
- test-case-engineer 升级到 v9.7.2：统一用例可读性判定口径——「校验」不再列为禁用抽象名词并同步 3 处正例；紧凑表格示例优先级改为 P2 并补充组内不少于 5 行的说明；完整用例示例改写为「测试步骤 + 关键检查点 + 业务结果」现行格式；新增可选「后置条件」字段（改状态或共用环境时必填），同步字段标准、示例与阶段 4 自检
- 新增实施计划文档：`docs/superpowers/plans/2026-07-21-skill-consistency-and-infra.md`
- test-case-engineer 升级到 v9.7.1：参考文件按真实读取路径重新切分——`writing-rules` 由 478 行降至 329 行，编排排序、失败语义、效率度量拆为 `case-arrangement` / `failure-semantics` / `efficiency-metrics` 三个按需文件；分层策略与默认输出类型并入 `test-levels`，消除分层双源；阶段 3 主读量减少约 30%
- state-machine-test-engineer 升级到 v1.7.6：MCP 探测与增强/独立/降级细则从 `state-machine-core.md` 拆到 `knowledge/mcp-enhancement.md`，core 由 347 行降至 299 行，必读路径不再包含可选增强细节
- 测试 skill 基线补强：state-machine 评估用例增至 15 条（补非法跳转建模缺口、幂等、消息乱序、超时重试），test-strategy 增至 15 条（补准入阈值口径与资源估算缺基线）；新增 `docs/skill-evaluation/reports/2026-10-31-baseline.md` 记录版本、体量与用例基线，并明确未执行模型评测
- 测试 skill 文档一致性：performance / strategy 的 SKILL 末尾版本历史改为指向 README，消除与 frontmatter 的双源与陈旧列表；test-data-generator 补 CHANGELOG；bundle 入口新增「7 维度 / 10 类场景 / 10 维度」计数术语消歧
- testing-bundle 升级到 v3.5.1：失败模式表、上下文传递 schema 与路由/安装反例下沉到 `knowledge/routing-fallbacks.md`，入口由 200 行降至 155 行，只保留三条降级底线与引用；路由行为不变
- 修复测试 skill 基线：state-machine-test-engineer 入口移除硬编码版本 v1.2.1（与 frontmatter 1.7.5 漂移）；frontend-test-preparation 补齐 version 1.0.0、CHANGELOG 与 10 条行为 + 4 条触发评估用例，纳入版本同步与 CI 校验；同步根 README、testing README、技能总览与项目结构的版本引用
- testing-bundle 升级到 v3.5.0：接入 frontend-test-preparation 为第 8 个专业子 skill，新增八路单意图路由与链 9（前端测试准备 → 用例编写）；新增「意图解析」三要素判定，禁止只凭单个关键词路由；单意图路由表补充评审组织信号（评审方案/覆盖度汇报/规模化评审），失败模式新增评审类歧义处置；同步 README、技能总览、安装说明、插件清单、使用示例与评估用例，混合链由 8 条增至 9 条
- test-case-engineer 升级到 v9.7.0：新增「写作风格与信息密度」——用例优先面向人类可读，标题需一眼定位测试点，步骤只保留改变状态或提供输入的操作并删除复述前置条件/无信息量导航/解释性文字，预期结果统一为「位置 + 对象 + 状态/值」并禁止评价词、愿望式与无关事实；writing-examples 新增语气与信息密度对照及啰嗦版/精简版示例，anti-patterns 新增 6 条反模式，阶段 3/4 自检与 Prompt 模板同步更新
- test-case-engineer 升级到 v9.6.0：新增评审方案子模式 `knowledge/review-plan.md`——面向产品/UI/前端/后端组织评审材料，包含评审类型与角色分工（参考 ISO/IEC 20246 / IEEE 1028）、需求追溯矩阵、覆盖度画像（需求覆盖率/场景覆盖率/高风险覆盖率）、业务语言的测试思路说明、会前材料与 60 分钟议程、结论三态与行动项闭环，并附按角色检查清单与度量口径误用表
- test-case-engineer 升级到 v9.5.0：新增规模化评审子模式 `knowledge/large-scale-review.md`——用例数 >100 或用户要求评审方案/排期时，先做规模画像，再按全量分批/分层抽样/增量/混合选策略，强制全量清单（P0/主流程）不可抽样，抽样使用模块 × 优先级分层、每层 20%、固定 sample_seed 保证可复现，输出含批次计划/抽样计划/维度分工/日程/收敛指标的评审方案，分批执行后聚合系统性问题并声明未评审范围
- 新增工程化基础设施：LICENSE / CONTRIBUTING.md / .github 模板 / CI workflow
- test-case-engineer 升级到 v8.6.0：新增「用例编排与排序规范」——默认策略一按用户旅程编排（入口 → 初始状态 → 创建 → 查询 → 编辑 → 删除 → 恢复 → 辅助操作，阶段内正向先行、同级按优先级）；需求庞大时策略二按功能内聚性模块化分组（模块间依赖拓扑排序、组内按用户旅程）；含策略决策规则、通用排序规则与 ID 联动约定；阶段 3 CHECKPOINT 与阶段 4 自检清单新增编排检查项
- test-case-engineer 升级到 v8.3.0：生成流程新增「原文问题清单」机制——阶段 1 输出模板新增「原文问题清单」字段（序号/原文位置/问题类型/问题描述/影响范围/处置），阶段 1/2/3/4 发现需求/代码/口述原文问题（模糊/矛盾/缺失/错误）时回填该清单，阶段 4 行为约束从"发现遗漏直接补充到用例，不另外说明"调整为"源于原文问题的遗漏同时回填清单"，阶段 4 自检清单新增「原文问题回填」检查项
- `check-skill-consistency.py` 新增 3 项检查：模式定义一致性（core.md vs SKILL.md vs README.md）、安全约束覆盖（shell 执行点是否有安全引用）、core.md 行数阈值（≤500 行）

### Changed
- test-case-engineer P0 修复：删除 docs/ 过时文件（skill-analysis.md / user-guide.md）；修正 README.md 与 SKILL.md 模式必读范围矛盾；新增 prompt injection 防御（quickstart.md 安全约束章节 + knowledge 文件安全引用）
- test-case-engineer P1 修复：core.md 拆分（715→494 行，编写铁律迁移至 writing-rules.md）；test-prompts.json 结构化 expectations + trigger_evals；补全回归验证清单模式定义；README.md 去重（258→157 行）；声明增量评审 git 仓库前置条件
- test-case-engineer SKILL.md 同步回归验证清单模式（四种→五种模式、模式读取矩阵、知识库表、快速上手）
- bug-analyzer quickstart.md 新增「安全约束」章节（文件路径消毒 + 禁止事项）
- change-impact-analyzer diff-modes.md 新增「安全约束：命令注入防护」章节（参数校验 + 禁止拼接）

### Removed
- 移除 `.trae/documents/skill-evaluation-methodology.md`：v1.0 时期的旧版方法论副本（491 行），现行版已至 v1.5（940 行），该副本无任何引用且落后 6 个版本
- 移除根目录 `knowledge/`：沿用旧 skill 名 `test-engineer` 的产品知识库（README 仍写"测试工程师技能（test-engineer）"），实际加载路径已迁移至 `plugins/testing/skills/test-case-engineer/knowledge/products/`，两份内容不同且根目录这份无人引用
- 移除 `plugins/testing/skills/bug-analyzer/docs/` 空目录

## [testing-bundle-3.1.1] - 2026-07-22

### Added
- 声明 review-checker MCP Server 为 test-case-engineer 评审模式的可选增强组件（10 维度确定性校验，与 state-machine-testing MCP 增强对称）

### Changed
- bundle 版本 v3.1.0 → v3.1.1
- 路由契约修复：删除"意图不明确时默认路由到 test-case-engineer"的兜底规则，改为"持续追问，仅当用户明确授权'你来决定'时才默认路由"，消除与路由决策表"追问用户"的冲突
- change-impact-analyzer 归属修正：从"外部 skill，需单独安装"修正为"testing plugin 内第 6 个协同 skill（`skills: "./skills/"` 已包含）"，同步安装说明、协同表、快速上手
- bug-analyzer knowledge 文件数从 2 个补齐到 4 个（新增 report-template.md / defensive-test-points.md）
- change-impact-analyzer SKILL.md 从 815 行精简到 398 行，下沉到 4 个 knowledge 子文件（diff-modes / cross-impact-analysis / report-template / anti-patterns）
- 版本单一来源：同步 frontmatter / 正文标题 / 架构图 / 3 个 plugin manifest / CHANGELOG / test-prompts 版本号至 v3.1.1

### Fixed
- wechat-formatter plugin.json 版本号从 2.0.0 统一到 3.0.0（与 SKILL.md frontmatter 同步）
- test-case-engineer README 版本历史补全 v8.1.0 条目
- state-machine-test-engineer SKILL.md / quickstart.md 标注 MCP Server v0.1.0 协议层未完成状态

## [testing-bundle-3.1.0] - 2026-07-21

### Added
- 新增混合意图链 6：评审 → 覆盖缺口验证（test-case-engineer 评审模式 → change-impact-analyzer 做 git diff × 用例交叉验证）
- 新增混合意图链 7：评审 → 风险用例根因反推（test-case-engineer 评审模式 → bug-analyzer 按五步定位法反推根因）
- test-case-engineer 升级到 v8.2.0：评审模式新增第 10 维度「语义一致性冲突检测」（跨用例前后语义冲突：前置条件矛盾 / 同输入异预期 / 依赖闭环）
- change-impact-analyzer 升级到 v1.1.0：阶段 3 末尾新增 🔴 CHECKPOINT（让用户校对两类问题分析结果后再生成最终报告），anti-patterns.md 第 2 条改为"两条通道分类"（测试基础设施 vs 测试用例作为覆盖证据）

### Changed
- bundle 版本 v3.0.0 → v3.1.0
- 混合意图链数 5 条 → 7 条
- 子 skill 数 5 核心 + 1 协同（change-impact-analyzer 随 testing plugin 整体安装获得）
- 评审模式成为混合意图链起点（链 6/7 均以评审为上游）
- 失败模式表新增"链 6 降级"方向性指导模板

### Breaking Changes

- 新增链 6/7 依赖 change-impact-analyzer 与 bug-analyzer，按需安装时需注意覆盖

## [testing-bundle-3.0.0] - 2026-07-18

### Added
- testing-bundle v3.0.0：5-way 路由 + 5 条混合意图链 + 状态机测试集成
- state-machine-test-engineer v1.0.0：状态机驱动的状态型需求测试（10 类场景穷举 + 4 个行业模板 + 可选 MCP Server）
- change-impact-analyzer v1.0.0：独立 skill，四阶段工作流 + 七种 diff 模式

### Changed
- testing-bundle 路由从 4-way 扩展到 5-way（新增状态机测试路由）
- test-case-engineer 升级到 v8.1.0：新增用例拆分与合并平衡策略

## [wechat-formatter-3.0.0] - 2026-07-15

### Added
- wechat-formatter v3.0.0：6 种排版风格 + 高级排版模块（9 大类 + `:::module` 语法）+ Brand Profile
- 新增 apple 与 cyber 两种风格
- 新增 layout/ 目录与 brand/ 目录

### Changed
- 五阶段工作流重构（分析内容 → 匹配风格 → 执行排版 → 输出校验 → 生成 HTML）

## [testing-bundle-2.0.0] - 2026-07-10

### Added
- testing-bundle v2.0.0：4-way 路由（test-strategy / test-case / performance / bug-analyzer）
- performance-test-engineer v1.0.0：资源/架构层瓶颈定位（USE 方法 + 6 类瓶颈模式）
- test-strategy-engineer v1.0.0：项目级测试策略（五阶段 + 风险矩阵 + 准入准出）
- bug-analyzer v1.0.0：Bug 根因分析（五步定位法 + 5 Whys + 鱼骨图）

### Changed
- test-case-engineer 从 test-engineer v7.0.0 拆分而来，专注正向用例生成

[Unreleased]: https://github.com/liu-YLY/my-skills/compare/main...HEAD
[testing-bundle-3.1.1]: https://github.com/liu-YLY/my-skills/releases/tag/v3.1.1-testing
[testing-bundle-3.1.0]: https://github.com/liu-YLY/my-skills/releases/tag/v3.1.0-testing
[testing-bundle-3.0.0]: https://github.com/liu-YLY/my-skills/releases/tag/v3.0.0-testing
[wechat-formatter-3.0.0]: https://github.com/liu-YLY/my-skills/releases/tag/v3.0.0-wechat
[testing-bundle-2.0.0]: https://github.com/liu-YLY/my-skills/releases/tag/v2.0.0-testing
