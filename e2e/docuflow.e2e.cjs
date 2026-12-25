const fs = require("node:fs");
const path = require("node:path");

function loadPlaywright() {
  const candidates = [
    "playwright",
    "D:\\supervibecode\\pyforge\\node_modules\\playwright",
    "D:\\supervibecode\\pyforge\\node_modules\\@playwright\\test",
    "D:\\supervibecode\\call-md\\node_modules\\playwright",
  ];
  for (const c of candidates) {
    try {
      return require(c);
    } catch {
      // try next
    }
  }
  throw new Error("Playwright not found");
}

function findChromium() {
  const candidates = [
    "C:\\Users\\Admin\\AppData\\Local\\ms-playwright\\chromium-1234\\chrome-win64\\chrome.exe",
    "C:\\Users\\Admin\\AppData\\Local\\ms-playwright\\chromium-1228\\chrome-win64\\chrome.exe",
  ];
  for (const p of candidates) {
    if (fs.existsSync(p)) return p;
  }
  return undefined;
}

(async () => {
  const { chromium } = loadPlaywright();
  const baseUrl = "http://127.0.0.1:8200";
  const outDir = path.resolve(__dirname, "..", "docs", "screenshots");
  fs.mkdirSync(outDir, { recursive: true });

  const pageErrors = [];
  const consoleErrors = [];
  const serverErrors = [];
  const api404s = [];

  const browser = await chromium.launch({
    headless: true,
    executablePath: findChromium(),
  });
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await context.newPage();

  page.on("pageerror", (err) => pageErrors.push(err.message));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  page.on("response", (resp) => {
    const status = resp.status();
    const url = resp.url();
    if (status >= 500) serverErrors.push(`${status} ${url}`);
    if (status === 404 && url.includes("/api/")) api404s.push(`${status} ${url}`);
  });

  // 1. Overview (all 8 PyForge engines live + Demo Counsel Sign-In)
  await page.goto(baseUrl, { waitUntil: "networkidle", timeout: 30000 });
  await page.waitForSelector("text=8/8 Live", { timeout: 15000 });
  await page.getByRole("button", { name: /Demo Counsel Sign-In/i }).click();
  await page.waitForSelector("text=counsel@docuflow.ai", { timeout: 15000 });
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(outDir, "01-overview.png"), fullPage: false });

  // 2. Visual DAG Studio (@xyflow/react + live 5-node Kahn topological run)
  await page.getByRole("link", { name: "DAG Studio" }).first().click();
  await page.waitForSelector("text=Contract Review DAG Studio", { timeout: 15000 });
  await page.waitForSelector("text=Executive Redline", { timeout: 10000 });
  await page.getByRole("button", { name: /Run DAG Flow/i }).click();
  await page.waitForSelector("text=DAG completed (5 nodes", { timeout: 25000 });
  await page.waitForTimeout(700);
  await page.screenshot({ path: path.join(outDir, "02-workflow-dag-studio.png"), fullPage: false });

  // 3. Documents & Storage Upload + Detail + Comment
  await page.getByRole("link", { name: "Documents" }).first().click();
  await page.waitForSelector("text=Enterprise SaaS Master Services Agreement", { timeout: 10000 });
  const tmpContract = path.join(process.env.TEMP || "C:\\Temp", "vendor-sla-draft.md");
  fs.writeFileSync(
    tmpContract,
    "# Vendor SLA Draft\n\nVendor accepts unlimited liability and agreement shall auto-renew annually.\n"
  );
  await page.locator('input[type="file"]').setInputFiles(tmpContract);
  await page.waitForSelector("text=Vendor Sla Draft", { timeout: 15000 });
  await page.screenshot({ path: path.join(outDir, "03-documents.png"), fullPage: false });

  await page.getByRole("link", { name: /Enterprise SaaS Master Services Agreement/i }).click();
  await page.waitForSelector("text=Extracted Risk Clauses", { timeout: 10000 });
  await page.getByPlaceholder("Add counsel redline note...").fill("Cap aggregate liability at 12 months fees.");
  await page.getByRole("button", { name: "Post", exact: true }).click();
  await page.waitForSelector("text=Cap aggregate liability at 12 months fees.", { timeout: 10000 });
  await page.waitForTimeout(400);
  await page.screenshot({ path: path.join(outDir, "04-document-detail.png"), fullPage: false });

  // 4. Standalone Python Edge Function Risk Scanner
  await page.getByRole("link", { name: "Risk Scanner" }).first().click();
  await page.waitForSelector("text=Python Edge Risk Scanner", { timeout: 10000 });
  await page.getByRole("button", { name: /Run Python Edge Function/i }).click();
  await page.waitForSelector("text=runtime: python", { timeout: 15000 });
  await page.waitForTimeout(500);
  await page.screenshot({ path: path.join(outDir, "05-analyzer.png"), fullPage: false });

  // 5. AI Legal Copilot (PyForge AI Gateway)
  await page.getByRole("link", { name: "AI Copilot" }).first().click();
  await page.waitForSelector("text=Grounded Legal AI Copilot", { timeout: 10000 });
  await page.getByRole("button", { name: /Summarize the top liability risk/i }).click();
  await page.waitForSelector("text=/\\d+ms/", { timeout: 20000 });
  await page.waitForTimeout(600);
  await page.screenshot({ path: path.join(outDir, "06-copilot.png"), fullPage: false });

  // 6. Compliance Ops (Schedules, Realtime, Secrets, RBAC, Function Logs, Audits)
  await page.getByRole("link", { name: "Compliance Ops" }).first().click();
  await page.waitForSelector("text=docuflow-expiry-audit", { timeout: 10000 });
  await page.waitForSelector("text=docuflow:reviews:*", { timeout: 10000 });
  await page.waitForSelector("text=DOCUFLOW_SIGNING_SECRET", { timeout: 10000 });
  await page.waitForTimeout(400);
  await page.screenshot({ path: path.join(outDir, "07-compliance.png"), fullPage: false });

  // 7. Mobile Responsive (390x844, 0 horizontal overflow)
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("link", { name: "Overview" }).first().click();
  await page.waitForSelector("text=8/8 Live", { timeout: 10000 });
  await page.waitForTimeout(400);
  const mobileOverflowPx = await page.evaluate(
    () => document.documentElement.scrollWidth - window.innerWidth
  );
  await page.screenshot({ path: path.join(outDir, "08-mobile.png"), fullPage: false });

  await browser.close();

  const summary = { pageErrors, consoleErrors, serverErrors, api404s, mobileOverflowPx };
  console.log(JSON.stringify(summary, null, 2));
  if (
    pageErrors.length ||
    consoleErrors.length ||
    serverErrors.length ||
    api404s.length ||
    mobileOverflowPx > 1
  ) {
    process.exit(1);
  }
})();
