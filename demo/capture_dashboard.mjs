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
const refreshSourceOnly = process.argv.includes("--refresh-source");
const refreshMatchedOnly = process.argv.includes("--refresh-matched");
fs.mkdirSync(frameDir, { recursive: true });

const baseUrl = process.env.SKYSENSE_DASHBOARD_URL || "http://127.0.0.1:8765";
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

async function dashboardPage(name, subsection) {
  if (!page.url().startsWith(baseUrl)) {
    await page.goto(baseUrl, { waitUntil: "networkidle", timeout: 60000 });
  }
  await page.getByTestId("stSidebar").getByText(name, { exact: true }).click();
  if (subsection) await page.getByText(subsection, { exact: true }).first().click();
  await page.waitForTimeout(1000);
  await page.evaluate(() => window.scrollTo(0, 0));
}

async function slowScroll(i, count) {
  if (i > count * 0.35) await page.evaluate(() => window.scrollBy(0, 45));
}

async function captureSource() {
  const excerpts = [
    ["data.py", 117, 144, "Parsing and consolidating the weather snapshots"],
    ["features.py", 17, 31, "Chronological splits and exact calendar joins"],
    ["models.py", 122, 137, "Ensemble weights from validation RMSE"],
  ];
  for (const [file, first, last, title] of excerpts) {
    const lines = fs.readFileSync(path.join(root, "src", "skysense", file), "utf8").split(/\r?\n/);
    const code = lines.slice(first - 1, last).map((line, index) =>
      String(first + index).padStart(3) + "  " + line
    ).join("\n").replaceAll("&", "&amp;").replaceAll("<", "&lt;");
    const codeFont = last - first > 20 ? "21px/1.23" : "23px/1.5";
    await page.setContent(`<!doctype html><meta charset=utf-8><body style="margin:50px 84px;background:#fbfcfc;color:#182833;font:28px Arial"><h1 style="font-size:44px">${title}</h1><p>src/skysense/${file}</p><pre style="background:#edf2f5;padding:24px;font:${codeFont} Consolas;white-space:pre-wrap">${code}</pre>`);
    await capture(4);
  }
}

async function captureMatchedComparison() {
  await page.setContent(`<!doctype html><meta charset="utf-8"><style>
    body{margin:100px 140px;background:#fbfcfc;color:#182833;font:32px Arial}
    h1{font-size:54px}table{border-collapse:collapse;width:1250px}
    th,td{padding:18px;text-align:left;border-bottom:1px solid #cad5dc}
    th{background:#eef2f5}small{font-size:25px;color:#435563}
    </style><h1>Matched one-day temperature test</h1>
    <p>11,167 shared test rows</p>
    <table><tr><th>Model</th><th>RMSE (°C)</th></tr>
    <tr><td>Persistence</td><td>3.325</td></tr>
    <tr><td>Validation-weighted ensemble</td><td>2.651</td></tr>
    <tr><td>HistGradientBoosting</td><td>2.635</td></tr></table>
    <p><strong>20.3% lower ensemble RMSE than persistence</strong></p>
    <small>Earlier per-model ensemble score: 2.656 °C on 11,335 rows.</small>`);
  await capture(9);
}

if (refreshMatchedOnly) {
  if (!fs.existsSync(path.join(frameDir, "frame_00235.jpg"))) throw new Error("Existing 118-second capture required");
  frame = 130;
  await captureMatchedComparison();
  await browser.close();
  if (frame !== 148) throw new Error("Matched comparison must end at 74 seconds");
  process.exit(0);
}
if (refreshSourceOnly) {
  if (!fs.existsSync(path.join(frameDir, "frame_00235.jpg"))) throw new Error("Existing 118-second capture required");
  frame = 200;
  await captureSource();
  await browser.close();
  if (frame !== 224) throw new Error("Source segment must end at 112 seconds");
  process.exit(0);
}

await page.setContent(titleCard(false), { waitUntil: "domcontentloaded" });
await capture(8);

await page.goto(baseUrl, { waitUntil: "networkidle", timeout: 60000 });
await dashboardPage("Data cleaning and preprocessing");
await capture(17, slowScroll);

await dashboardPage("Exploratory data analysis");
await capture(8, slowScroll);
await dashboardPage("Anomaly detection");
await capture(7, slowScroll);

await dashboardPage("Forecasting and ensemble results", "Model comparison");
await capture(14, slowScroll);
try {
  await page.getByLabel("Target").click();
  await page.getByText("precip_mm", { exact: true }).last().click();
  await page.waitForTimeout(700);
} catch {}
await page.evaluate(() => window.scrollTo(0, 0));
await capture(11, slowScroll);

await captureMatchedComparison();
await dashboardPage("Feature importance");
await capture(6, slowScroll);

await dashboardPage("Climate and environmental analysis", "Seasonal patterns");
await capture(7, slowScroll);
await dashboardPage("Climate and environmental analysis", "Weather and air quality");
await capture(7, slowScroll);
await dashboardPage("Feature importance");
try { await page.getByText("SHAP", { exact: true }).click(); await page.waitForTimeout(700); } catch {}
await capture(6, slowScroll);

await captureSource();

await page.setContent(titleCard(true), { waitUntil: "domcontentloaded" });
await capture(6);

await browser.close();
if (frame !== 236) throw new Error(`Expected 236 frames, captured ${frame}`);
console.log(JSON.stringify({ frameDir, frames: frame, seconds: frame / 2 }));
