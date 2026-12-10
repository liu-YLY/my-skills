# Changelog

本文件记录 test-case-executor 所有版本变更。格式遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，版本号遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/)。

---

## [0.5.0] - 2026-12-10

### Added

- 新增「记录时机」：开始执行、取得证据、判定完成、恢复夹具或变更账号状态时当场登记
- 执行记录模板拆为即时层与汇总层，即时层一行一事实、只追加不覆盖，汇总层在用例闭合时整理并回填平台
- 批量与多 agent 执行要求子执行者把已发生事实即时追加到指定记录位置，主执行者只合并当前值、不代写

### Changed

- 逐例执行要求取证与登记在同一次操作内完成，未登记不开下一分组或下一例
- 按章程探索要求变化当场登记，未登记不继续下一步
