// Node runner for the regression checks (used by .github/workflows/dashboard-checks.yml). Usage: node dashboard/run_checks.js
// Loads the same scripts as test.html into one vm context (no DOM, no Worker pool), runs dwzChecks(), exits 1 on any failure that is not listed in KNOWN_FAIL.
const fs = require("fs"), path = require("path"), vm = require("vm");
const ctx = vm.createContext({ console }); ctx.globalThis = ctx;
for (const f of ["data.js", "defaults.js", "engine.js", "params.js", "golden.js", "golden_ltc.js", "checks.js"]) vm.runInContext(fs.readFileSync(path.join(__dirname, f), "utf8"), ctx, { filename: f });
const KNOWN_FAIL = JSON.parse(fs.readFileSync(path.join(__dirname, "known_fail.json"), "utf8"));
const res = vm.runInContext("dwzChecks()", ctx);
let bad = 0, known = 0, fixed = 0;
for (const r of res) {
  const key = r.sec + " | " + r.name, isKnown = KNOWN_FAIL.includes(key);
  if (!r.ok && !isKnown) { bad++; console.log("FAIL  " + key + "  " + r.detail); }
  else if (!r.ok) { known++; console.log("known " + key + "  " + r.detail); }
  else if (isKnown) { fixed++; console.log("now passes (remove from known_fail.json): " + key); }
}
console.log(`${res.length} checks, ${res.length - bad - known} passed, ${known} known failures, ${bad} unexpected failures, ${fixed} known failures now passing`);
process.exit(bad ? 1 : 0);
