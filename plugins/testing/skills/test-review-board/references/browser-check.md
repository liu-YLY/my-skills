# 在浏览器核验评审页

生成后就在当前会话使用已可用的浏览器工具、浏览器自动化或桌面浏览器，打开本次生成的 HTML。先看页面标题和业务视图是否出现，再按页面可见的文字点击一条有来源的规则或业务节点。选择该页实际存在的用例和来源。

1. 从规则进入用例。若规则先打开测试点，再点「查看用例」。确认目标用例的标题、测试步骤和预期结果已显示。多条用例时先展开目标卡片。
2. 从用例点「定位规则」或对应业务图的定位入口。确认对应规则或节点已突出显示。
3. 点该规则或节点的来源，确认弹窗出现并显示正确的来源和原文。点「关闭」，检查选中的规则或节点及键盘焦点回到原处。弹窗会保留当前地址，等待弹窗或正文可见即可。

本机已有 Ego Lite 时，可从 shell 直接打开成品并取得可点击的快照。把下面的地址替换为生成文件的绝对地址；后续仍用 `nodejs -e`，并复用同一个浏览器空间。

```sh
ego-browser nodejs -e 'const task = await taskSpace("评审页核验"); const page = task.page("p1"); await page.goto("file:///tmp/review.html"); console.log(await page.snapshot());'
```

## 可运行示例

从技能目录生成规则表示例。

```sh
python3 scripts/render_review.py assets/rules-example/review.json --output /tmp/review-board-rules.html
```

在已有 Playwright 及其浏览器的 Node.js 工作目录运行下面的命令。使用系统已安装的 Chromium 时，可设置 `REVIEW_CHROMIUM_PATH` 为浏览器可执行文件的绝对路径。脚本针对示例里的 R-01 与 TC-01，核验实际评审页时按上面的步骤选择对应控件。

```sh
node --input-type=module - /tmp/review-board-rules.html <<'JS'
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
import { chromium } from "playwright";

const executablePath = process.env.REVIEW_CHROMIUM_PATH;
const browser = await chromium.launch(executablePath ? { executablePath } : {});
try {
  const page = await browser.newPage();
  await page.goto(pathToFileURL(process.argv[2]).href);
  await page.getByRole("heading", { name: "订单导出 · 字段权限评审", exact: true }).waitFor();

  await page.getByRole("link", { name: "查看没有订单导出权限的 1 个测试点", exact: true }).click();
  await page.getByRole("link", { name: "查看导出入口和请求的权限校验的 1 条用例", exact: true }).click();
  const useCase = page.locator('details[data-case="TC-01"][open]');
  await useCase.getByText("导出请求被拒绝，提示无权限。", { exact: true }).waitFor();

  await page.getByRole("link", { name: /无权限账号提交订单导出.*定位规则/ }).click();
  const row = page.getByRole("row").filter({ hasText: "没有订单导出权限" });
  await row.locator('a.rule-return').waitFor();

  const source = page.locator('a[href="#source-SRC-PRD"]:visible').first();
  await source.click();
  const dialog = page.getByRole("dialog", { name: "示例需求 · 导出权限", exact: true });
  await dialog.getByText(/核对无导出权限的请求/).waitFor();
  await dialog.getByRole("button", { name: "关闭", exact: true }).click();
  await dialog.waitFor({ state: "hidden" });
  assert.equal(await source.evaluate(link => link === document.activeElement), true);
  console.log("已在浏览器点验 R-01 → TC-01 → R-01 → 来源；关闭后焦点返回来源入口。");
} finally {
  await browser.close();
}
JS
```

交付时记录文件、实际点击的路径和观察结果。遇到浏览器不可用或本地文件无法打开时，记录具体原因，以及已完成的生成校验或 DOM 模拟。
