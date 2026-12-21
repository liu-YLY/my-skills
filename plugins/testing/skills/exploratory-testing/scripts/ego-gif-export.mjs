import { mkdir, readFile, writeFile } from "node:fs/promises";
import { dirname, isAbsolute } from "node:path";

const filePicker = "input[type=file]";
const exportPage =
  "data:text/html;charset=utf-8," +
  encodeURIComponent(
    '<!doctype html><title>本地 GIF 导出</title><input type="file" aria-label="录屏原片">',
  );

export async function exportRecordingGif(
  task,
  inputPath,
  outputPath,
  { frameRate = 8, maxWidth } = {},
) {
  if (!isAbsolute(inputPath) || !isAbsolute(outputPath))
    throw new Error("GIF 导出需要绝对输入和输出路径");
  if (!Number.isInteger(frameRate) || frameRate < 1 || frameRate > 50) {
    throw new Error("GIF 帧率须为 1–50 的整数");
  }
  if (maxWidth !== undefined && (!Number.isInteger(maxWidth) || maxWidth < 1)) {
    throw new Error("GIF 最大宽度须为正整数");
  }

  const encoderSource = await readFile(
    new URL("./vendor/gifenc.esm.js", import.meta.url),
    "utf8",
  );
  const page = await task.newPage();
  try {
    await page.goto(exportPage);
    await page.setInputFiles(filePicker, [inputPath]);
    const duration = await page.evaluate(startGifExport, {
      encoderSource,
      frameRate,
      maxWidth,
    });
    await page.waitForFunction(() => globalThis.gifExport.finished, undefined, {
      timeout: Math.max(30_000, Math.ceil(duration * 5_000)),
    });
    const result = await page.evaluate(() => {
      const { error, bytes, width, height, frames } = globalThis.gifExport;
      return { error, size: bytes?.length, width, height, frames };
    });
    if (result.error) throw new Error(result.error);

    const chunks = [];
    const chunkSize = 64 * 1024;
    for (let offset = 0; offset < result.size; offset += chunkSize) {
      const chunk = await page.evaluate(
        ({ offset, chunkSize }) =>
          globalThis.gifExport.bytes
            .subarray(offset, offset + chunkSize)
            .toBase64(),
        { offset, chunkSize },
      );
      chunks.push(Buffer.from(chunk, "base64"));
    }
    await mkdir(dirname(outputPath), { recursive: true });
    await writeFile(outputPath, Buffer.concat(chunks), { flag: "wx" });
    return {
      path: outputPath,
      bytes: result.size,
      width: result.width,
      height: result.height,
      frames: result.frames,
    };
  } finally {
    await page.close();
  }
}

async function startGifExport({ encoderSource, frameRate, maxWidth }) {
  const file = document.querySelector("input[type=file]").files[0];
  const video = document.createElement("video");
  const videoURL = URL.createObjectURL(file);
  const encoderURL = URL.createObjectURL(
    new Blob([encoderSource], { type: "text/javascript" }),
  );
  const state = { finished: false };
  globalThis.gifExport = state;

  function videoEvent(event, start) {
    return new Promise((resolve, reject) => {
      function ready() {
        video.removeEventListener("error", failed);
        resolve();
      }
      function failed() {
        video.removeEventListener(event, ready);
        reject(new Error(video.error?.message || "Ego Lite 无法解码 MP4"));
      }
      video.addEventListener(event, ready, { once: true });
      video.addEventListener("error", failed, { once: true });
      start();
    });
  }

  await videoEvent("loadeddata", () => {
    video.src = videoURL;
  });
  const duration = video.duration;
  if (!Number.isFinite(duration) || duration <= 0)
    throw new Error("MP4 时长无效");
  const { GIFEncoder, quantize, applyPalette } = await import(encoderURL);
  URL.revokeObjectURL(encoderURL);
  const canvas = document.createElement("canvas");
  canvas.width = Math.min(video.videoWidth, maxWidth ?? video.videoWidth);
  canvas.height = Math.max(
    1,
    Math.round((video.videoHeight * canvas.width) / video.videoWidth),
  );
  const context = canvas.getContext("2d", { willReadFrequently: true });
  const gif = GIFEncoder();

  async function encodeFrames() {
    const frames = Math.ceil(duration * frameRate);
    for (let frame = 0; frame < frames; frame++) {
      const start = frame / frameRate;
      if (frame > 0)
        await videoEvent("seeked", () => {
          video.currentTime = start;
        });
      context.drawImage(video, 0, 0, canvas.width, canvas.height);
      const pixels = context.getImageData(
        0,
        0,
        canvas.width,
        canvas.height,
      ).data;
      const palette = quantize(pixels, 256);
      const end = Math.min(duration, (frame + 1) / frameRate);
      const delay = 10 * (Math.round(end * 100) - Math.round(start * 100));
      gif.writeFrame(
        applyPalette(pixels, palette),
        canvas.width,
        canvas.height,
        {
          palette,
          delay: Math.max(20, delay),
        },
      );
    }
    gif.finish();
    Object.assign(state, {
      bytes: gif.bytesView(),
      width: canvas.width,
      height: canvas.height,
      frames,
    });
  }

  void encodeFrames()
    .catch((error) => {
      state.error = error instanceof Error ? error.message : String(error);
    })
    .finally(() => {
      video.removeAttribute("src");
      video.load();
      URL.revokeObjectURL(videoURL);
      state.finished = true;
    });
  return duration;
}
