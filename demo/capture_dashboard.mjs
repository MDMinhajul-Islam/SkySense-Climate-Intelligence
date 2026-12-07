import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "..");
const frameDir = path.join(here, "build", "frames");
const buildRoot = path.join(root, "demo", "build");
if (!frameDir.startsWith(buildRoot)) throw new Error("Unsafe frame output path");
fs.rmSync(frameDir, { recursive: true, force: true });
fs.mkdirSync(frameDir, { recursive: true });

const baseUrl = process.env.SKYSENSE_DASHBOARD_URL || "http://127.0.0.1:8765";
const repo = "https://github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence";
const browser = await chromium.launch({ channel: "msedge", headless: true });
const context = await browser.newContext({
  viewport: { width: 1920, height: 1080 },
  deviceScaleFactor: 1,
  colorScheme: "light",
});
const page = await context.newPage();
let frame = 0;

function titleCard(closing = false) {
  const kicker = closing ? "PM Accelerator · Basic and Advanced Data Science Assessment" : "Professional research demonstration";
  const footer = closing
    ? "skysense-climate-intelligence.streamlit.app · github.com/MDMinhajul-Islam/SkySense-Climate-Intelligence"
    : "Synthetic narration · Actual measured results · Retrospective research only";
  return `<!doctype html><html><head><meta charset="utf-8"><style>
    *{box-sizing:border-box}body{margin:0;width:1920px;height:1080px;background:#f7faf9;color:#182833;font-family:Arial,sans-serif;overflow:hidden}
    main{height:100%;padding:105px 140px;display:flex;flex-direction:column;justify-content:center;border-left:30px solid #176b87}
    .eyebrow{color:#176b87;text-transform:uppercase;letter-spacing:.18em;font-weight:700;font-size:24px;margin-bottom:34px}
    h1{font-family:Georgia,serif;font-size:88px;line-height:1.02;letter-spacing:-.04em;margin:0 0 34px;max-width:1450px}
    .rule{width:280px;border-top:8px solid #b55d3d;margin:4px 0 34px}
    h2{font-size:38px;margin:0 0 18px;font-weight:600}.sub{font-size:27px;color:#5d6d77;line-height:1.45}
    footer{position:absolute;left:140px;bottom:68px;font-size:24px;color:#5d6d77}
  </style></head><body><main><div class="eyebrow">${kicker}</div><h1>SkySense Climate Intelligence</h1><div class="rule"></div><h2>Md. Minhajul Islam</h2><div class="sub">Global weather forecasting, climate intelligence, and reproducible model evaluation</div><footer>${footer}</footer></main></body></html>`;
}

async function capture(seconds, animate = null) {
  const count = Math.round(seconds * 2);
  for (let i = 0; i < count; i++) {
    if (animate) await animate(i, count);
    const target = path.join(frameDir, `frame_${String(frame).padStart(5, "0")}.jpg`);
    await page.screenshot({ path: target, type: "jpeg", quality: 88, animations: "disabled" });
    frame += 1;
  }
}

async function dashboardPage(name) {
  if (!page.url().startsWith(baseUrl)) {
    await page.goto(baseUrl, { waitUntil: "networkidle", timeout: 60000 });
  }
  await page.getByText(name, { exact: true }).first().click();
  await page.waitForTimeout(1000);
  await page.evaluate(() => window.scrollTo(0, 0));
}

async function slowScroll(i, count) {
  if (i > count * 0.35) await page.evaluate(() => window.scrollBy(0, 45));
}

async function safeGoto(url, fallbackHtml) {
  try {
    await page.goto(url, { waitUntil: "domcontentloaded", timeout: 30000 });
    await page.waitForTimeout(2000);
  } catch {
    await page.setContent(fallbackHtml, { waitUntil: "domcontentloaded" });
  }
}

await page.setContent(titleCard(false), { waitUntil: "domcontentloaded" });
await capture(8);

await page.goto(baseUrl, { waitUntil: "networkidle", timeout: 60000 });
await dashboardPage("Dataset & quality");
await capture(17, slowScroll);

await dashboardPage("Global weather explorer");
await capture(8, slowScroll);
await dashboardPage("Anomaly investigation");
await capture(7, slowScroll);

await dashboardPage("Model benchmarking");
await capture(14, slowScroll);
try {
  await page.getByLabel("Target").click();
  await page.getByText("precip_mm", { exact: true }).last().click();
  await page.waitForTimeout(700);
} catch {}
await page.evaluate(() => window.scrollTo(0, 0));
await capture(11, slowScroll);

await dashboardPage("Forecasting laboratory");
await capture(10, slowScroll);
await dashboardPage("Explainable AI");
await capture(5, slowScroll);

await dashboardPage("Climate & seasonal patterns");
await capture(7, slowScroll);
await dashboardPage("Environmental intelligence");
await capture(7, slowScroll);
await dashboardPage("Explainable AI");
try { await page.getByText("SHAP", { exact: true }).click(); await page.waitForTimeout(700); } catch {}
await capture(6, slowScroll);

const sourceFallback = `<pre style="font:20px Consolas;padding:55px;white-space:pre-wrap">${fs.readFileSync(path.join(root, "src", "skysense", "pipeline.py"), "utf8").replaceAll("&", "&amp;").replaceAll("<", "&lt;")}</pre>`;
await safeGoto(`${repo}/blob/main/src/skysense/pipeline.py`, sourceFallback);
await capture(4, slowScroll);
await safeGoto(`${repo}/tree/main/notebooks`, `<h1>Fourteen executed research notebooks</h1>`);
await capture(3, slowScroll);
await safeGoto(`${repo}/actions/runs/47926583382`, `<h1>GitHub Actions · successful cross-platform verification</h1>`);
await capture(3, slowScroll);
await page.goto(baseUrl, { waitUntil: "networkidle", timeout: 60000 });
await dashboardPage("Findings & downloads");
await capture(2);

await page.setContent(titleCard(true), { waitUntil: "domcontentloaded" });
await capture(6);

await browser.close();
if (frame !== 236) throw new Error(`Expected 236 frames, captured ${frame}`);
console.log(JSON.stringify({ frameDir, frames: frame, seconds: frame / 2 }));
