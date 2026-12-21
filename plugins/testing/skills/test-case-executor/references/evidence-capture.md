# 测试证据采集

## 页面原图

在目标成功、失败或拒绝状态出现时立即截图。每张图注明场景、执行时间、页面或路由、轮次、文件位置及其能证明的断言。

- 原现场结果、过程状态、到期后观察、另轮 UI 复验分别说明。
- 过程图可以补充步骤，不能冒称最终结果；一个分支图不能覆盖互斥分支。
- 原 API 秒级验证和后来页面补拍分别保存，不合成一轮执行。
- 同一真实原图可关联确实相关的用例，说明共享断言；附件数不等于不同画面数。
- 纯接口用例若没有页面现场，保留原始接口及状态审计并注明执行层次，不编造图片。若用户要求页面证据，则列明缺口，补跑可达页面分支。
- 不用生成的汇总卡、接口结果渲染图、普通登录页或无关页面填补业务现场缺口。

采集时避开密码、OTP、完整 Token 和访问链接。若原图包含敏感值，按项目规则受控保存和处理，报告保留原图来源、处理方式与可证明范围；不要将重新绘制图片冒称原图。

## 按需录屏

静态结果截图，需要回放时只录与判据相关的操作段。开始前避开凭据等敏感信息。

按任务设置视口，将目标标签页的 `page`、唯一的 MP4 绝对路径和业务操作传给 [录屏脚本](../scripts/ego-page-recording.mjs)。Ego Lite 以实际视口尺寸录可见网页，帧率上限为 24 fps。录制、动作、断言和停止在同一次 `ego-browser nodejs` 调用中完成。跨标签或调用时分段录制，或截图说明缺口。回看确认关键变化和最终状态入镜。

用稳定定位器，或在录制启动后重新取快照引用。终态是关键判据时补截图。录屏失败单独记证据缺口，业务回调沿用原返回值和错误，无需重做动作。

### 运行命令和依赖

需要 Ego Lite（用 `ego-browser --version` 检查）和完整的 Skill 目录。GIF 导出使用内置浏览器解码和随 Skill 分发的 `gifenc`，无需另装 Node.js、npm 包或 FFmpeg。macOS Ego Lite `0.6.4.31` 已实测，Windows 待实测。

把 `skillDir` 换成当前 Skill 的安装目录，脚本和示例页均从该目录加载。下例录制本地订单摘要，输出 MP4 和 PNG。

```bash
ego-browser nodejs -e '
const { mkdtemp } = await import("node:fs/promises");
const { tmpdir } = await import("node:os");
const { basename, join } = await import("node:path");
const { pathToFileURL } = await import("node:url");
const skillDir = "/当前Skill的绝对目录";
const output = await mkdtemp(join(tmpdir(), "ego-evidence-"));
const task = await taskSpace(basename(output));
console.log({ spaceId: task.spaceId, output });
const page = task.page("p1");
const { recordPage } = await import(pathToFileURL(join(skillDir, "scripts/ego-page-recording.mjs")).href);
await page.goto(pathToFileURL(join(skillDir, "evals/order-filter.html")).href + "?variant=b");
await page.waitForSelector("#summary", { state: "visible" });
await recordPage(page, join(output, "order-summary.mp4"), async () => {
  await page.waitForTimeout(500);
  await page.click("#summary");
  await page.waitForSelector("loc=role:heading[name=\"订单摘要\"]", { state: "visible" });
  await page.screenshot({ path: join(output, "order-summary.png") });
  await page.waitForTimeout(800);
});
'
```

需要 GIF 时，用试跑输出的 `spaceId`、`output` 和同一个 `skillDir` 调用 [导出脚本](../scripts/ego-gif-export.mjs)。默认 8 fps，保留原片尺寸，可传 `{ frameRate, maxWidth }` 调整。导出失败时保留 MP4。依赖许可见 [gifenc 许可证](../scripts/vendor/gifenc-LICENSE.md)。

```bash
ego-browser nodejs -e '
const { join } = await import("node:path");
const { pathToFileURL } = await import("node:url");
const skillDir = "/当前Skill的绝对目录";
const output = "/上一步输出的临时目录";
const task = await taskSpace(123);
const { exportRecordingGif } = await import(pathToFileURL(join(skillDir, "scripts/ego-gif-export.mjs")).href);
console.log(await exportRecordingGif(task, join(output, "order-summary.mp4"), join(output, "order-summary.gif")));
'
```

录制及按需导出结束后，用原 `spaceId` 关闭试跑空间。文件保留在 `output` 目录。

```bash
ego-browser nodejs -e 'const task = await taskSpace(123); await task.finish({ keep: [] });'
```

按场景和轮次保存证据，记录格式、路径及覆盖动作。按当前项目约定关联附件并核对归属。

## 采集故障的执行分支

业务动作、业务断言、截图/快照/录屏、发布附件和最终恢复分别记录结果。采集异常时保留后续必要分组的前置，按实际情况继续执行和收尾。

| 实际情况 | 当下动作 | 后续范围 |
| --- | --- | --- |
| A 业务成功，截图抛错 | 保存已发生请求与状态，记录 A 图缺失 | 核前置有效后执行独立 B，保留 A 原会话/文档供授权内补拍 |
| 只因标题或无关图表等待超时 | 核必要路由、真实身份和本例业务状态 | 可取得现场则直接采集，不为标题不匹配重做业务 |
| 采集器未收到事件 | 查询同次页面请求缓存或已存审计 | 找回原结果，不重发会改变状态的请求 |
| 请求已提交、业务结果未知 | 只读核对实际状态及提交次数 | 未明前不重试，不宣称此前操作为零 |
| 身份错误、前置失效或授权耗尽 | 暂停依赖动作并按当前状态收尾 | 独立授权工作可继续，不能带病完成受影响组 |

新增或修改执行器时，至少用局部假数据验证采集异常不跳过后续独立业务组、最终恢复仍执行，并核脚本断言没有强于原判据。用例只要求形成锁时，实际403不能因脚本预设401就判失败；若协议明确规定状态码，仍验证该码。保留同次真实响应与状态以修正采集，不为脚本假设重做一次性业务。

等待条件取实际 DOM、导航事件或本例必要状态。不把无关的固定标题写成成功前置；核心身份或必要业务内容仍须按用例断言检查。

## 按断言区分验证方式

记清谁在何时执行，也写清哪一段真实发生。沿用现有记录，在动作旁标明方式，混合链路分开写。按用例需要取证。

| 观察方式 | 能确认什么 | 还需要什么才能扩大结论 |
| --- | --- | --- |
| 真实页面操作 | 当时的输入和可见结果 | 持久化需重新读取，外部送达需接收记录 |
| 直调真实接口 | 该请求和响应 | 页面展示需回到页面验证 |
| 代理回放或桩响应 | 指定输入下实际执行的前端分支 | 标明替换点、响应和保留的真实步骤。服务是否产生该响应需另验 |
| 查库或日志 | 同一对象的记录或处理阶段 | 用请求或业务标识关联。已入队不能证明对方收到 |
| 源码或历史证据 | 相应版本的逻辑或当时结果 | 保留版本和轮次，不计本轮实测 |

例如，回放超时后列表清空。若只验页面在指定响应下能否保留旧数据，且原判据明确要求保留，可判该项失败。若要验真实超时能否触发提示，回放只证明页面部分。缺少触发环境就记阻塞和剩余断言。没有明确预期时先记现象和待确认项。
