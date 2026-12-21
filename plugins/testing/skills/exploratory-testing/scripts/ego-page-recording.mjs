import { mkdir, writeFile } from "node:fs/promises";
import { dirname, isAbsolute } from "node:path";

async function readRecording(page, handle) {
  const chunks = [];
  try {
    for (;;) {
      const { data, base64Encoded, eof } = await page.cdp("IO.read", {
        handle,
        size: 256 * 1024,
      });
      chunks.push(Buffer.from(data, base64Encoded ? "base64" : "utf8"));
      if (eof) break;
    }
  } finally {
    await page.cdp("IO.close", { handle });
  }
  return Buffer.concat(chunks);
}

export async function recordPage(page, outputPath, run) {
  let started;
  try {
    if (!isAbsolute(outputPath)) throw new Error("录屏需要使用绝对输出路径");
    const viewport = await page.evaluate(() => ({
      maxWidth: innerWidth,
      maxHeight: innerHeight,
    }));
    started = await page.cdp("Page.startScreenRecording", {
      ...viewport,
      audio: false,
      frameRate: 24,
    });
  } catch (error) {
    console.warn(
      JSON.stringify({ recording: { path: outputPath, error: String(error) } }),
    );
  }

  try {
    return await run();
  } finally {
    if (started) {
      try {
        const stopped = await page.cdp("Page.stopScreenRecording");
        const video = await readRecording(
          page,
          stopped.stream ?? started.stream,
        );
        if (video.subarray(4, 8).toString() !== "ftyp")
          throw new Error("Ego Lite 未返回 MP4 视频");
        await mkdir(dirname(outputPath), { recursive: true });
        await writeFile(outputPath, video, { flag: "wx" });
        console.log(
          JSON.stringify({
            recording: { path: outputPath, bytes: video.length },
          }),
        );
      } catch (error) {
        console.warn(
          JSON.stringify({
            recording: { path: outputPath, error: String(error) },
          }),
        );
      }
    }
  }
}
