// Dashboard UI for the NT$ Die-with-Zero model. For education and research only; not investment advice.
(function () {
  "use strict";
  const D = DWZ_DATA, A0 = D.ages[0];
  const { DEF, buildP } = DWZ_PARAMS;
  const dispWork = (() => { let t = 0, c = 0; D.ages.forEach((a, i) => { if (a >= 30 && a <= 64) { t += D.profile.disp_income[i]; c++; } }); return t / c; })(), ratioNA = D.income_mean / dispWork;

  const CTL = DWZ_PARAMS.CTL, normalize = DWZ_PARAMS.normalize, META = DWZ_PARAMS.META;
  let clampNotes = []; // corrections made by normalize (URL values, typed values); shown above the conclusion
  let importInfo = ""; // message about the last settings import; cleared by the next edit (see schedule)
  function showClamp() { const el = $("clampMsg"); if (!el) return; const parts = []; if (importInfo) parts.push(importInfo); if (clampNotes.length) parts.push(clampNotes.join("；") + "。超出範圍的輸入會讓結果失去意義。"); el.style.display = parts.length ? "block" : "none"; el.textContent = parts.join(" "); }
  let S; { const init = normalize(readHash()); S = init.S; clampNotes = init.notes; if (clampNotes.length) history.replaceState(null, "", "#" + hashOf(S)); } // keep the address bar in step with the corrected values
  const q = k => D.quintile[k];
  const QK = Object.keys(D.quintile);
  const quintilePreset = i => { const inc = Math.round(q(QK[i]).disp * ratioNA); return { incomeWork: inc, incomeRet: Math.round(inc * D.ret_income / D.income_mean), w0: Math.round(0.3 * inc) }; };
  const PRESETS = [
    ["全國平均（基準）", {}],
    ["低所得 20%", quintilePreset(0)], ["中間 20%", quintilePreset(2)], ["高所得 20%", quintilePreset(4)],
    ["只領勞保年金", { incomeRet: 231744 }], ["55 歲退休", { retire: 55 }], ["70 歲退休", { retire: 70 }],
    ["很怕風險 γ=3", { gamma: 3 }], ["死時剩零 b=0", { b: 0 }], ["股票 4%（較樂觀）", { muE: 4 }], ["醫療 ×2.5", { medMult: 2.5 }],
    ["低報酬 股0.5%", { muE: 0.5, muB: 0 }], ["多活 5 年", { shift: 5 }], ["名目年金 2%通膨", { pensionInfl: 2 }], ["加稅 10%", { taxWork: 10, taxPension: 5, taxGain: 15 }],
  ];

  // ---------- helpers ----------
  const $ = id => document.getElementById(id);
  const fmt = x => Number.isFinite(x) ? Math.round(x).toLocaleString("en-US") : "—";
  const wan = x => Number.isFinite(x) ? (x / 1e4).toLocaleString("en-US", { maximumFractionDigits: 0 }) : "—";
  const pctf = x => (x * 100).toFixed(1) + "%";
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  function hexA(h, a) { h = h.replace("#", ""); const n = parseInt(h, 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; }

  // ---------- chart ----------
  function niceTicks(lo, hi, m) {
    const span = hi - lo || 1, raw = span / m, p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p;
    const st = (f < 1.5 ? 1 : f < 3 ? 2 : f < 7 ? 5 : 10) * p, t = [];
    for (let v = Math.ceil(lo / st) * st; v <= hi + 1e-9; v += st) t.push(Math.round(v / st) * st);
    return t;
  }
  const charts = {};
  const MIN_PATHS = 100;
  function drawChart(id, cfg, hover) {
    const cv = $(id); charts[id] = cfg;
    const dpr = window.devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight;
    if (!W || !H) return;
    cv.width = W * dpr; cv.height = H * dpr;
    const g = cv.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    const L = 58, R = 14, T = 14, B = 28, pw = W - L - R, ph = H - T - B;
    let lo = Infinity, hi = -Infinity;
    cfg.series.forEach(s => { (s.lo || s.y).forEach(v => { if (Number.isFinite(v)) lo = Math.min(lo, v); }); (s.hi || s.y).forEach(v => { if (Number.isFinite(v)) hi = Math.max(hi, v); }); });
    (cfg.points || []).forEach(p => { lo = Math.min(lo, p.y); hi = Math.max(hi, p.y); });
    if (cfg.zero) { lo = Math.min(lo, 0); }
    if (cfg.ymin !== undefined) lo = cfg.ymin;
    if (cfg.clipHi !== undefined) hi = Math.min(hi, cfg.clipHi);
    const pad = (hi - lo) * 0.05 || 1; if (cfg.ymin === undefined) lo -= pad; hi += pad;
    const x0 = cfg.x0, x1 = cfg.x1, X = v => L + (v - x0) / (x1 - x0) * pw, Y = v => T + ph - (Math.min(Math.max(v, lo), hi) - lo) / (hi - lo) * ph;
    g.font = "11.5px sans-serif"; g.textBaseline = "middle";
    (cfg.stages || []).forEach((st, i) => { g.fillStyle = hexA(css("--c4"), i % 2 ? 0.07 : 0.14); g.fillRect(X(st.a), T, X(st.b) - X(st.a), ph); g.fillStyle = css("--ink2"); g.textAlign = "center"; g.textBaseline = "top"; g.fillText(st.label, (X(st.a) + X(st.b)) / 2, T + 2); });
    g.textBaseline = "middle";
    niceTicks(lo, hi, 5).forEach(v => { const y = Y(v); g.strokeStyle = css("--grid"); g.lineWidth = 1; g.beginPath(); g.moveTo(L, y); g.lineTo(W - R, y); g.stroke(); g.fillStyle = css("--ink2"); g.textAlign = "right"; g.fillText(cfg.yfmt(v), L - 6, y); });
    g.textAlign = "center"; g.textBaseline = "top";
    for (let a = Math.ceil(x0 / 5) * 5; a <= x1; a += 5) { g.fillStyle = css("--ink2"); g.fillText(a, X(a), H - B + 8); }
    if (cfg.zero) { g.strokeStyle = css("--ink2"); g.lineWidth = 1; g.beginPath(); g.moveTo(L, Y(0)); g.lineTo(W - R, Y(0)); g.stroke(); }
    (cfg.vlines || []).forEach(v => { g.setLineDash([3, 3]); g.strokeStyle = css("--c4"); g.beginPath(); g.moveTo(X(v), T); g.lineTo(X(v), T + ph); g.stroke(); g.setLineDash([]); });
    cfg.series.forEach(s => {
      if (s.lo) { g.fillStyle = hexA(s.color, s.alpha || 0.15); g.beginPath(); s.x.forEach((a, i) => { const f = i ? g.lineTo : g.moveTo; f.call(g, X(a), Y(s.hi[i])); }); for (let i = s.x.length - 1; i >= 0; i--) g.lineTo(X(s.x[i]), Y(s.lo[i])); g.closePath(); g.fill(); }
      else { g.strokeStyle = s.color; g.lineWidth = s.w || 2; g.setLineDash(s.dash || []); g.beginPath(); let st = false; s.x.forEach((a, i) => { if (!Number.isFinite(s.y[i])) { st = false; return; } if (!st) { g.moveTo(X(a), Y(s.y[i])); st = true; } else g.lineTo(X(a), Y(s.y[i])); }); g.stroke(); g.setLineDash([]); }
    });
    if (cfg.alive) { // late ages rest on few surviving paths: shade them and say so
      const ti = cfg.alive.findIndex((n, i) => i > 0 && n < MIN_PATHS);
      if (ti > 0) { const xa = X(cfg.series[0].x[ti]); g.fillStyle = hexA(css("--panel"), 0.6); g.fillRect(xa, T, L + pw - xa, ph); g.fillStyle = css("--ink2"); g.textAlign = "right"; g.textBaseline = "top"; g.font = "11px sans-serif"; g.fillText("仍活著的模擬人生少於 " + MIN_PATHS + " 個，僅供參考", L + pw - 4, T + ph - 18); g.font = "11.5px sans-serif"; cfg._thin = ti; }
    }
    (cfg.points || []).forEach(p => { g.fillStyle = css("--ink"); g.strokeStyle = css("--panel"); g.lineWidth = 2; g.beginPath(); const x = X(p.x), y = Y(p.y); g.moveTo(x, y - 6); g.lineTo(x + 6, y); g.lineTo(x, y + 6); g.lineTo(x - 6, y); g.closePath(); g.stroke(); g.fill(); });
    if (hover !== undefined && hover !== null) {
      const x = X(cfg.series[0].x[hover]); g.strokeStyle = css("--ink2"); g.lineWidth = 1; g.beginPath(); g.moveTo(x, T); g.lineTo(x, T + ph); g.stroke();
      cfg.series.filter(s => !s.lo && Number.isFinite(s.y[hover])).forEach(s => { g.fillStyle = s.color; g.strokeStyle = css("--panel"); g.lineWidth = 2; g.beginPath(); g.arc(x, Y(s.y[hover]), 4, 0, 6.3); g.stroke(); g.fill(); });
    }
    cfg._geom = { L, R, pw, x0, x1 };
  }
  function bindHover(id) {
    const cv = $(id), tip = $("tip");
    cv.addEventListener("mousemove", ev => {
      const cfg = charts[id]; if (!cfg || !cfg._geom) return;
      const r = cv.getBoundingClientRect(), gm = cfg._geom, a = gm.x0 + (ev.clientX - r.left - gm.L) / gm.pw * (gm.x1 - gm.x0);
      const xs = cfg.series[0].x; let i = Math.round(a - xs[0]); if (i < 0 || i >= xs.length) { tip.style.display = "none"; return; }
      drawChart(id, cfg, i);
      const rows = cfg.series.filter(s => s.name).map(s => `<div><span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:${s.color};margin-right:6px"></span>${s.name}：<b>${s.lo ? cfg.yfmt(s.lo[i]) + " – " + cfg.yfmt(s.hi[i]) : cfg.yfmt(s.y[i])}</b></div>`).join("");
      tip.innerHTML = `<div><b>${xs[i]} 歲</b>${cfg.alive ? `<span style="color:var(--ink2);font-size:11px">｜仍活著 ${cfg.alive[i]} 個模擬人生${cfg.alive[i] < MIN_PATHS ? "（太少，易跳動）" : ""}</span>` : ""}</div>${rows}`; tip.style.display = "block";
      tip.style.left = Math.min(ev.clientX + 14, window.innerWidth - 260) + "px"; tip.style.top = (ev.clientY + 14) + "px";
    });
    cv.addEventListener("mouseleave", () => { tip.style.display = "none"; if (charts[id]) drawChart(id, charts[id]); });
  }

  // ---------- run + render ----------
  let last = null, snap = null, timer = null, runSeq = 0;
  function convert(out, U) { // units of U -> NT$ arrays
    const sc = b => b.map(r => r.map(v => v * U));
    return { ages: out.ages, W: sc(out.W), T: sc(out.T), S: sc(out.S), inc: out.inc.map(v => v * U), med: out.med.map(v => v * U), out };
  }
  function schedule() { importInfo = ""; runSeq++; rangeTok++; DWZ_POOL.cancel("range"); $("btnRange").disabled = false; $("rangeOut").innerHTML = ""; $("rangeMsg").textContent = ""; clearTimeout(timer); history.replaceState(null, "", "#" + hashOf(S)); timer = setTimeout(run, 180); $("busy").style.display = "block"; }
  const STRESS = { years: 3, ret: -0.15 }; // illustrative, not a forecast and not calibrated: stocks fall 15% a year for the first 3 years of retirement (about -39% cumulative)
  const FIELD_NAMES = { start: "目前年齡", retire: "退休年齡", w0: "目前持有資產", cmin: "最低生活消費", inc: "所得（可能是工作期年所得 ≤ 0）", qx: "死亡率表", gamma: "風險趨避 γ", beta: "時間偏好 β", b: "遺產動機 b", sdE: "股票波動", sdB: "債券波動", corr: "股債相關", muE: "股票報酬", muB: "債券報酬", houseH: "房產", houseAge: "房產變現年齡", medWork: "工作期自付醫療", medScale: "65 歲以上自付醫療", ltcCost: "長照年費用", ltcTarget: "一生長照機率", ltcMort: "長照死亡風險倍數" };
  function showRunError(e) { // calculation failed: say so instead of leaving "計算中…" on screen
    const m = /INVALID_PARAM:(\w+)/.exec(String(e && e.message || e)), what = m ? "「" + (FIELD_NAMES[m[1]] || m[1]) + "」的值無法計算" : "計算發生錯誤（" + String(e && e.message || e).slice(0, 80) + "）";
    $("concl").innerHTML = `<span class="warn"><b>沒有算出結果：</b>${what}。圖表仍是上一次的結果，請改回合理的數字，或</span> <button id="btnErrReset" class="primary">還原為預設值</button>`;
    $("btnErrReset").onclick = () => { S = Object.assign({}, DEF); snap = null; clearRB(); clampNotes = []; showClamp(); syncControls(); schedule(); };
  }
  const valStr = v => typeof v === "number" ? (Math.abs(v) >= 1000 ? fmt(v) : String(Math.round(v * 100) / 100)) : String(v);
  const LABELS = {}; CTL.forEach(([t, items]) => items.forEach(it => LABELS[it[0]] = it[1]));
  // Difference attribution: how much would the median monthly consumption move if each changed input went back to the national-average default?
  // One DP run per changed input (same seed, 1,500 paths); effects are one-at-a-time and need not add up.
  let wfDraw = null; // redraws the attribution waterfall (on resize)
  function drawWaterfall(id, rows, sg) { // horizontal waterfall: totals are bars, steps float from the running level
    const cv = $(id); if (!cv) return;
    const dpr = window.devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight; if (!W || !H) return;
    cv.width = W * dpr; cv.height = H * dpr;
    const g = cv.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    const L = Math.min(150, W * 0.34), R = 70, T = 6, rh = 28, pw = W - L - R;
    let run = rows[0].total; const spans = rows.map(r => { if (r.total !== undefined) { run = r.total; return { a: null, b: r.total }; } const a = run; run += r.d; return { a, b: run }; });
    let lo = Infinity, hi = -Infinity; spans.forEach(s => { [s.a, s.b].forEach(v => { if (v !== null) { lo = Math.min(lo, v); hi = Math.max(hi, v); } }); });
    const pad = (hi - lo) * 0.12 || 1; lo -= pad; hi += pad;
    const X = v => L + (v - lo) / (hi - lo) * pw;
    g.font = "12px sans-serif"; g.textBaseline = "middle";
    rows.forEach((r, i) => {
      const y = T + i * rh + 4, h = rh - 10, s = spans[i], tot = r.total !== undefined;
      g.fillStyle = css("--ink"); g.textAlign = "right"; g.fillText(r.label.length > 11 ? r.label.slice(0, 10) + "…" : r.label, L - 8, y + h / 2);
      const xa = tot ? X(lo) : X(Math.min(s.a, s.b)), xb = tot ? X(s.b) : X(Math.max(s.a, s.b));
      g.fillStyle = tot ? (i ? css("--c1") : css("--c4")) : (r.d >= 0 ? css("--c3") : css("--c2"));
      g.fillRect(xa, y, Math.max(xb - xa, 2), h);
      g.fillStyle = css("--ink2"); g.textAlign = "left"; g.fillText(tot ? fmt(r.total) : sg(r.d), Math.max(xb, xa) + 6, y + h / 2);
      if (i < rows.length - 1) { g.strokeStyle = css("--grid"); g.beginPath(); g.moveTo(X(s.b), y + h); g.lineTo(X(s.b), y + rh); g.stroke(); }
    });
  }
  function runAttr(seq, out) {
    const box = $("attr"); DWZ_POOL.cancel("attr");
    const keys = Object.keys(DEF).filter(k => S[k] !== DEF[k]).sort((x, y) => BASIC.includes(y) - BASIC.includes(x)).slice(0, 8);
    if (!keys.length) { box.style.display = "none"; return; }
    box.style.display = "block"; box.textContent = "計算與全國平均的差異…";
    const kA = Math.max(65, out.ages[0]), cur = Object.assign({}, S);
    const job = s => { const U = s.incomeWork; return DWZ_POOL.run({ P: buildP(s), N: 1500, seed: 7 }, "attr").then(o => { const i = kA - o.ages[0]; return i >= 0 && i < o.ages.length ? o.T[2][i] * U / 12 : NaN; }); };
    Promise.all([job(cur), job(DEF), ...keys.map(k => job(Object.assign({}, cur, { [k]: DEF[k] })))]).then(([ref, base, ...rs]) => {
      if (seq !== runSeq) return;
      const eff = keys.map((k, i) => ({ k, d: rs[i] - ref })).filter(e => Number.isFinite(e.d)).sort((a, b) => Math.abs(b.d) - Math.abs(a.d)).slice(0, 3);
      const sg = v => (v >= 0 ? "+" : "−") + fmt(Math.abs(v));
      const rows = eff.map(e => `<li><b>${LABELS[e.k] || e.k}</b>（你 ${valStr(cur[e.k])}／預設 ${valStr(DEF[e.k])}）：改回預設，每月會 ${sg(e.d)} 元</li>`).join("");
      const wf = [{ label: "全國平均設定", total: base }, ...eff.map(e => ({ label: LABELS[e.k] || e.k, d: -e.d })), { label: "其他／互相影響", d: (ref - base) - eff.reduce((s, e) => s - e.d, 0) }, { label: "你的設定", total: ref }];
      const wfAria = `${kA} 歲每月消費（中位，元）：全國平均設定 ${fmt(base)}，你的設定 ${fmt(ref)}，差 ${sg(ref - base)}。` + wf.filter(r => r.d !== undefined).map(r => `${r.label} ${sg(r.d)}`).join("；");
      box.innerHTML = `<b>和全國平均相比：</b>${kA} 歲每月消費（中位，單位：元／月，今天的新台幣）差 <b>${sg(ref - base)}</b> 元。<canvas id="c5" role="img" aria-label="${wfAria}" style="height:${wf.length * 28 + 34}px"></canvas><span class="hint">各項是「只把那一項改回預設」的估計，彼此互相影響，不一定相加，差額歸入「其他／互相影響」；橫軸不從 0 起算；每項用 1,500 條模擬估計，小於約 2% 的差異可能只是雜訊。${Object.keys(DEF).filter(k => S[k] !== DEF[k]).length > 8 ? "已改動超過 8 項，只比較了前 8 項（基本條件優先）。" : ""}</span><details style="margin-top:4px"><summary class="note">文字版與精確數字</summary>你的 ${kA} 歲每月消費約 <b>${fmt(ref)}</b> 元，全國平均設定下約 ${fmt(base)} 元。差距主要來自：<ul style="margin:4px 0 0 18px;padding:0">${rows}</ul></details>`;
      wfDraw = () => drawWaterfall("c5", wf, sg); wfDraw();
    }).catch(e => { console.error(e); if (seq === runSeq) box.style.display = "none"; });
  }
  function run() {
    const seq = ++runSeq, P = buildP(S), U = S.incomeWork, t0 = performance.now(), rule = { saveRate: S.ruleSave / 100, wd: S.ruleWd / 100, equity: S.ruleEq / 100 };
    const bAlt = S.b === 0 ? DEF.b : 0;
    // main run and the "other bequest motive" pass go to different workers at the same time; stale ones are dropped
    DWZ_POOL.cancel("main"); DWZ_POOL.cancel("attr");
    const pMain = DWZ_POOL.run({ P, N: 3000, seed: 7, rule, stress: STRESS }, "main");
    const pAlt = DWZ_POOL.run({ P: buildP(Object.assign({}, S, { b: bAlt })), N: 1500, seed: 7 }, "main");
    const pNo = S.ltc ? DWZ_POOL.run({ P: buildP(Object.assign({}, S, { ltc: 0 })), N: 1500, seed: 7 }, "main") : null;
    pMain.then(out => {
      if (seq !== runSeq) return;
      const prev = last;
      last = { P, U, out, c: convert(out, U), rule: convert(out.rule, U), ms: performance.now() - t0, alt: null, prev: prev ? { c65: prev.kp65, ret: prev.kpRet } : null };
      render(); $("busy").style.display = "none"; runAttr(seq, out);
      if (pNo) pNo.then(o => { if (seq !== runSeq || !last || last.out !== out) return; last.noLtc = { ret: o.retW * U, bq: o.bqMedian * U, exh: o.exhaustRate, c65: o.T[2][Math.max(65, o.ages[0]) - o.ages[0]] * U / 12 }; renderKpis(); }).catch(console.error);
      pAlt.then(a => {
        if (seq !== runSeq || !last || last.out !== out) return;
        last.alt = { b: bAlt, exh: a.exhaustRate, floor: a.floorAge, bq: a.bqMedian * U };
        renderKpis();
      }).catch(console.error);
    }).catch(e => { console.error(e); if (seq !== runSeq) return; $("busy").style.display = "none"; showRunError(e); });
  }
  function hashOf(s) { const q = new URLSearchParams(); Object.keys(DEF).forEach(k => { if (s[k] !== DEF[k]) q.set(k, s[k]); }); return q.toString(); }
  function readHash() { const q = new URLSearchParams(location.hash.replace(/^#/, "")), o = {}; Object.keys(DEF).forEach(k => { if (q.has(k)) o[k] = q.get(k).slice(0, 40); }); return o; } // raw strings; DWZ_PARAMS.normalize validates them
  function downloadCsv() {
    const { c, P, U } = last, rows = ["年齡,資產P10,資產P25,資產中位,資產P75,資產P90,月消費P10,月消費中位,月消費P90,年收入,年自付醫療,年投資中位"];
    c.ages.forEach((a, i) => rows.push([a, ...c.W.map(r => Math.round(r[i])), Math.round(c.T[0][i] / 12), Math.round(c.T[2][i] / 12), Math.round(c.T[4][i] / 12), Math.round(c.inc[i]), Math.round(c.med[i]), Math.round(c.S[2][i])].join(",")));
    rows.push("", "# 實質（今天）新台幣；存活者的分位數；模型估計，非預測、非投資建議；設定：" + (hashOf(S) || "基準"));
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob(["﻿" + rows.join("\n")], { type: "text/csv;charset=utf-8" })); a.download = "dwz_ntd.csv"; document.body.appendChild(a); a.click(); a.remove();
  }
  // ---------- settings export / import (JSON, versioned) ----------
  const SETTINGS_FORMAT = "dwz-ntd-settings", SETTINGS_VERSION = 1;
  function exportSettings() {
    const doc = { format: SETTINGS_FORMAT, version: SETTINGS_VERSION, exported: new Date().toISOString().slice(0, 10), note: "剩零儀表板（新台幣版）的完整輸入設定；金額為實質新台幣。教育與研究用途，非投資建議。", params: Object.assign({}, S) };
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([JSON.stringify(doc, null, 2)], { type: "application/json" })); a.download = "dwz_settings.json"; document.body.appendChild(a); a.click(); a.remove();
  }
  function importSettings(file) {
    const fail = m => { importInfo = "匯入失敗：" + m + "（設定沒有改變）"; showClamp(); };
    if (!file) return;
    if (file.size > 200000) return fail("檔案太大，不像設定檔");
    const fr = new FileReader();
    fr.onerror = () => fail("讀不到檔案");
    fr.onload = () => {
      let doc; try { doc = JSON.parse(String(fr.result)); } catch (e) { return fail("不是有效的 JSON"); }
      if (!doc || doc.format !== SETTINGS_FORMAT || !doc.params || typeof doc.params !== "object") return fail("這不是本儀表板匯出的設定檔");
      if (!Number.isInteger(doc.version) || doc.version < 1) return fail("檔案版本不明");
      if (doc.version > SETTINGS_VERSION) return fail("檔案版本 " + doc.version + " 比這個儀表板（版本 " + SETTINGS_VERSION + "）新，請改用較新的儀表板");
      const keys = Object.keys(DEF), unknown = Object.keys(doc.params).filter(k => !keys.includes(k)).length, missing = keys.filter(k => !Object.prototype.hasOwnProperty.call(doc.params, k)).length;
      const n = normalize(doc.params); S = n.S; clampNotes = n.notes; clearRB(); syncControls(); schedule();
      importInfo = "已匯入設定（檔案版本 " + doc.version + (doc.exported ? "，匯出於 " + String(doc.exported).slice(0, 10) : "") + "）" + (unknown ? "；忽略 " + unknown + " 個不認得的欄位" : "") + (missing ? "；缺少 " + missing + " 個欄位，已用預設值" : "") + "。";
      showClamp();
    };
    fr.readAsText(file);
  }
  const MODE_FIT = () => S.b === DEF.b, MODE_ZERO = () => S.b === 0;
  function renderKpis() {
    const { P, U, out, c, rule, alt, prev } = last, a0 = c.ages[0], at = (arr, a) => arr[2][a - a0];
    const cm = P.cmin * U, floorM = a => (cm + c.med[a - a0]) / 12;
    const kA = Math.max(65, a0), c65 = at(c.T, kA) / 12, c80 = c.ages.includes(80) ? at(c.T, 80) / 12 : NaN;
    last.kp65 = c65; last.kpRet = c.W[2][Math.max(P.retire - a0, 0)];
    const dlt = (v, p, f) => (p === undefined || p === null || !Number.isFinite(p) || Math.abs(v - p) < 1e-6) ? "" : `（較上次 ${v > p ? "+" : "−"}${f(Math.abs(v - p))}）`;
    const sfl = Number.isFinite(c80) && c.ages.includes(80) && c80 <= floorM(80) * 1.02;
    const tag = b => b === 0 ? "死時剩零" : "b=" + b;
    const exhMine = `${tag(S.b)}：<b>${pctf(out.exhaustRate)}</b>`;
    const exhAlt = alt ? `${tag(alt.b)}：<b>${pctf(alt.exh)}</b>` : "另一動機計算中…";
    const ri = Math.max(P.retire - a0, 0), p10 = c.W[0][ri], p90 = c.W[4][ri];
    const main = [
      [`${kA} 歲每月消費（中位）`, fmt(c65) + " 元", `含自付醫療；全國 65+ 平均 ${fmt(D.groups["65歲及以上"].cons / 12)}${dlt(c65, prev && prev.c65, v => fmt(v))}`],
      ["退休後資產用完、改靠最低生活保障的機率", pctf(out.exhaustRate), `${exhMine}｜${exhAlt}<br>＝資產降到 0.05 倍年所得以下、改由最低生活保障補足；不等於破產。傳統法則 ${pctf(out.rule.exhaustRate)}（口徑不同）`],
      [P.retire <= a0 ? "目前資產（僅存活者）" : "退休時資產（僅存活者）", wan(c.W[2][ri]) + " 萬", `P10 ${wan(p10)}／P90 ${wan(p90)} 萬${dlt(out.retW * U, prev && prev.ret, v => wan(v) + " 萬")}`],
      ["身後留下資產（中位數；模型結果，不是目標）", wan(out.bqMedian * U) + " 萬", alt ? `${tag(alt.b)}：${wan(alt.bq)} 萬` : "傳統法則 " + wan(out.rule.bqMedian * U) + " 萬"],
    ];
    const more = [
      ["資產高峰（中位）", wan(out.peakW * U) + " 萬", `${out.peakAge} 歲`],
      ["80 歲每月消費（中位）", Number.isFinite(c80) ? fmt(c80) + " 元" : "—", sfl ? "已貼在安全網下限：自有資產用完，由安全網補足" : `傳統法則 ${fmt(at(rule.T, 80) / 12)}`],
      ["資產見底中位年齡（安全網開始補足）", out.floorAge ? out.floorAge + " 歲" : "未見底", "中位數資產 < 0.05 倍年所得"],
      ["終身消費期望", wan(out.lifeCons * U) + " 萬", `傳統法則 ${wan(out.rule.lifeCons * U)} 萬；遺產與消費是互相替換，不能同時極大`],
    ];
    if (out.ltc) {
      const L = out.ltc, nl = last.noLtc, ds = (v, p, f) => `${v >= p ? "+" : "−"}${f(Math.abs(v - p))}`;
      more.unshift(["一生用到長照的比例（模擬）", pctf(L.everCare), `目標 ${pctf(L.targetEver)}；有用到的人終身長照費中位 ${wan(L.costEverMedian * U)} 萬，全體平均 ${wan(L.costMean * U)} 萬`]);
      more.unshift(["若不納入長照（對照）", nl ? `65 歲每月 ${fmt(nl.c65)} 元` : "計算中…", nl ? `退休資產 ${wan(nl.ret)} 萬（含長照 ${ds(c.W[2][ri], nl.ret, wan)} 萬）｜遺產中位 ${wan(nl.bq)} 萬（${ds(out.bqMedian * U, nl.bq, wan)} 萬）｜安全網 ${pctf(nl.exh)}（${(out.exhaustRate - nl.exh >= 0 ? "+" : "−") + pctf(Math.abs(out.exhaustRate - nl.exh))}）。對照組抽樣 1,500 條，小差異屬雜訊` : ""]);
    }
    const card = k => `<div class="kpi"><div class="l">${k[0]}</div><div class="v">${k[1]}</div><div class="d">${k[2]}</div></div>`;
    $("kpis").innerHTML = main.map(card).join(""); $("kpis2").innerHTML = more.map(card).join("");
    // conclusion sentence
    const mode = MODE_ZERO() ? "死時剩零（b=0）" : MODE_FIT() ? "依國人消費回推（b=" + DEF.b + "）" : "自訂（b=" + S.b + "）";
    let tail;
    if (S.b === 0) tail = out.floorAge ? `中位數那一組的資產約在 <b>${out.floorAge} 歲</b>用完，之後靠安全網補到最低生活水位；退休後有 <b>${pctf(out.exhaustRate)}</b> 的模擬人生需要安全網補足（不等於破產）。` : `退休後有 <b>${pctf(out.exhaustRate)}</b> 的模擬人生需要安全網補足（不等於破產）。`;
    else tail = `中位數那一組到 99 歲仍留有約 <b>${wan(c.W[2][99 - a0])} 萬</b>，這是遺產動機 b=${S.b} 的結果，不是「剩零」；退休後需安全網的機率 ${pctf(out.exhaustRate)}${alt ? "，若改成死時剩零則為 <b>" + pctf(alt.exh) + "</b>" : ""}。`;
    const avg = arr => arr.reduce((x, y) => x + y, 0) / arr.length;
    if (!S.netPen && out.exhaustRate >= 0.2) tail += `<br><span class="warn"><b>想避免動用安全網？</b>目前「避免動用安全網的強度」是 0，模型把安全網當免費保險，會刻意把自有資產花到見底。到左側「偏好」把它調到 3–10，模型會多存、少花，讓資產撐得更久。</span>`;
    let floorNote = ""; { // working years pinned to the safety-net floor: the optimizer has no choice there
      let n = 0, bind = 0, gap = 0; for (let i = 0; i < Math.min(P.retire - a0, c.ages.length); i++) { n++; if (c.T[2][i] <= (cm + c.med[i]) * 1.02) bind++; gap += Math.max(c.T[2][i] - c.inc[i], 0); }
      if (n >= 5 && bind / n >= 0.9) floorNote = `<br><span class="warn"><b>注意：</b>工作期的稅後所得（約每月 ${fmt(avg(c.inc.slice(0, n)) / 12)} 元）低於最低生活消費加醫療（約每月 ${fmt(avg(c.med.slice(0, n).map(m => cm + m)) / 12)} 元），每年約 ${wan(gap / n)} 萬的缺口由安全網補足，不是動用資產。這段年齡模型沒有可選擇的空間，所以「模型」「傳統法則」「安全網下限」三條線會重疊，資產也是 0。</span>`; }
    const ltcNote = out.ltc ? `<br>已納入<b>未驗證的示意</b>長照情境（費用與機率參數來源待查）：一生用到長照的比例約 ${pctf(out.ltc.everCare)}，年費用 ${wan(S.ltcCost)} 萬；「不納入」的對照見下方指標。` : "";
    const c25 = c.T[1][kA - a0] / 12, changedN = Object.keys(DEF).filter(k => S[k] !== DEF[k]).length;
    $("demo").style.display = changedN === 0 ? "block" : "none";
    showClamp();
    $("concl").innerHTML = `${mode}：在這組假設下，約一半的模擬人生在 ${kA} 歲每月能花 <b>${fmt(c65)}</b> 元以上（中位，含自付醫療）；較差的四分之一只有 <b>${fmt(c25)}</b> 元以下。${P.retire <= a0 ? "目前" : "退休時"}資產中位約 <b>${wan(c.W[2][ri])}</b> 萬（P10–P90：${wan(p10)}–${wan(p90)} 萬）。${tail}${ltcNote}${floorNote}<br><span class="note"><b>這是模擬結果，不是保證，也不是建議你該花多少。</b></span>`;
    const chips = [`工作期年所得 ${fmt(S.incomeWork)}`, `退休 ${S.retire} 歲`, `退休後年收入 ${fmt(S.incomeRet)}`, `${S.start > 25 ? "目前" : "起始"}資產 ${wan(S.w0)} 萬`];
    const changed = Object.keys(DEF).filter(k => S[k] !== DEF[k]).length;
    $("chips").innerHTML = chips.map(t => `<span class="chip">${t}</span>`).join("") + `<span class="chip">${changed ? "已改動 " + changed + " 項（相對基準）" : "全國平均基準"}</span>` +
      `<button id="btnLink" title="把目前設定編進網址">複製連結</button><button id="btnCsv" title="逐年資產、消費、收入、投資（新台幣）">下載 CSV</button><button id="btnExp" title="把全部輸入存成可重現的 JSON 檔（含版本號）">匯出設定</button><button id="btnImp" title="讀回之前匯出的設定檔，會取代目前所有輸入">匯入設定</button><span class="mode" role="group" aria-label="遺產動機"><button id="mFit" class="${MODE_FIT() ? "on" : ""}" aria-pressed="${MODE_FIT()}" title="b=${DEF.b}：由各年齡消費回推">依國人消費回推</button><button id="mZero" class="${MODE_ZERO() ? "on" : ""}" aria-pressed="${MODE_ZERO()}" title="b=0：效用最大化、死時剩零">死時剩零</button></span>`;
    $("btnLink").onclick = () => { const u = location.href; (navigator.clipboard ? navigator.clipboard.writeText(u) : Promise.reject()).then(() => { $("btnLink").textContent = "已複製"; setTimeout(() => $("btnLink").textContent = "複製連結", 1500); }, () => { prompt("複製這個連結：", u); }); };
    $("btnCsv").onclick = downloadCsv; $("btnExp").onclick = exportSettings; $("btnImp").onclick = () => $("impFile").click();
    $("mFit").onclick = () => { S.b = DEF.b; syncControls(); schedule(); };
    $("mZero").onclick = () => { S.b = 0; syncControls(); schedule(); };
  }
  function renderStress() {
    const { P, U, out, c } = last, box = $("stressOut"), a0 = c.ages[0], sc = convert(out.stress, U), spec = out.stressSpec;
    if (!spec || a0 >= P.retire + spec.years) { box.innerHTML = `<p class="note">起點年齡已晚於退休後前 ${spec ? spec.years : 3} 年，這個壓力測試不適用。</p>`; return; }
    const at = (cc, a) => cc.T[2][a - a0] / 12, wat = (cc, a) => cc.W[2][a - a0], ages = [P.retire + 5, 80].filter((a, i, r) => a >= a0 && a <= 99 && r.indexOf(a) === i);
    const rows = [];
    ages.forEach(a => { rows.push([`${a} 歲每月消費（中位）`, fmt(at(c, a)) + " 元", fmt(at(sc, a)) + " 元", at(sc, a) / at(c, a) - 1]); rows.push([`${a} 歲資產（中位）`, wan(wat(c, a)) + " 萬", wan(wat(sc, a)) + " 萬", wat(sc, a) / Math.max(wat(c, a), 1e-9) - 1]); });
    rows.push(["退休後資產用完、改靠最低生活保障的機率", pctf(out.exhaustRate), pctf(out.stress.exhaustRate), null, (out.stress.exhaustRate - out.exhaustRate) * 100]);
    rows.push(["身後留下資產（中位）", wan(out.bqMedian * U) + " 萬", wan(out.stress.bqMedian * U) + " 萬", out.stress.bqMedian / Math.max(out.bqMedian, 1e-9) - 1]);
    const d = (r) => r[3] === null ? `${r[4] >= 0 ? "+" : "−"}${Math.abs(r[4]).toFixed(1)} 個百分點` : `${r[3] >= 0 ? "+" : "−"}${Math.abs(r[3] * 100).toFixed(1)}%`;
    box.innerHTML = `<p class="sub">情境：從 ${P.retire} 歲退休起<b>連續 ${spec.years} 年，股票每年實質 −${Math.round(-spec.ret * 100)}%</b>（累積約 −${Math.round((1 - Math.pow(1 + spec.ret, spec.years)) * 100)}%），債券與其他年份照常。這是<b>示意用的壞情境，不是預測，數字也沒有經過歷史資料校準</b>；決策規則沿用原本的解，沒有因為預期壞報酬而重算（等於「事前沒料到」）。</p>` +
      `<div class="scroll"><table><tr><th>指標</th><th>原本</th><th>壞報酬情境</th><th>變化</th></tr>${rows.map(r => `<tr><td>${r[0]}</td><td>${r[1]}</td><td><b>${r[2]}</b></td><td>${d(r)}</td></tr>`).join("")}</table></div>` +
      `<p class="note">用同一組隨機數比較，所以差距主要來自這段壞報酬。主要模型假設每年報酬彼此獨立；這個測試只是用強制的順序補看「退休初期運氣差」的影響。</p>`;
  }
  // ---------- action plan table (P25 = conservative, with median) ----------
  let planRows = [];
  function renderPlan(st) {
    const { P, out, c } = last, a0 = c.ages[0], endA = 99, tb = $("planTbl");
    const flipA = out.flipAge, floorA = out.floorAge;
    const set = new Set([a0, P.retire, 65, 80, 90]);
    for (let a = Math.ceil(a0 / 5) * 5; a <= 95; a += 5) set.add(a);
    if (flipA) set.add(flipA);
    if (floorA) set.add(floorA);
    const ages = [...set].filter(a => a >= a0 && a <= 95 && a - a0 < c.ages.length).sort((x, y) => x - y);
    const stageOf = a => { const s = st.find(s => a >= s.a && a < s.b); return s ? s.label : "—"; };
    const mo = v => fmt(v / 12), sg = v => (v < 0 ? "−" : "") + fmt(Math.abs(v) / 12);
    planRows = [["年齡", "階段", "每月可花・偏保守(P25)", "每月可花・中位", "每月投資・偏保守(P25)", "每月投資・中位", "資產檢查點・偏保守(P25，萬)", "資產檢查點・中位(萬)", "警戒線 P10(萬)", "本年重點"]];
    const rowsHtml = ages.map(a => {
      const i = a - a0, few = out.alive[i] < 50, nets = c.W[2][i] < 0.05 * last.U && a >= P.retire;
      const notes = [];
      if (a === a0) notes.push("起點（今天）");
      if (a === P.retire) notes.push("退休：開始提領");
      if (flipA && a === flipA) notes.push("開始動用資產");
      if (floorA && a === floorA) notes.push("自有資產近用完，靠安全網補足");
      if (a === 65) notes.push("65 歲檢視：長照／醫療風險升高");
      if (nets && !(floorA && a === floorA)) notes.push("安全網補足中");
      if (few) notes.push("存活樣本少，僅供參考");
      const row = [a, stageOf(a), few ? "—" : mo(c.T[1][i]), few ? "—" : mo(c.T[2][i]), few ? "—" : sg(c.S[1][i]), few ? "—" : sg(c.S[2][i]), few ? "—" : wan(c.W[1][i]), few ? "—" : wan(c.W[2][i]), few ? "—" : wan(c.W[0][i]), notes.join("；")];
      planRows.push(row);
      return `<tr${a === P.retire ? ' style="font-weight:600"' : ""}>${row.map((v, j) => `<td${j === 9 ? ' style="white-space:normal;min-width:11em"' : ""}>${v}</td>`).join("")}</tr>`;
    });
    tb.innerHTML = "<tr>" + planRows[0].map(h => `<th>${h}</th>`).join("") + "</tr>" + rowsHtml.join("");
    $("planNote").textContent = "每月投資為負（−）＝當年平均每月動用資產；階段以中位數判定。表中「偏保守」不是保證下限，只是較差四分之一情境的水準；P10 以後的情境仍可能發生。";
  }
  function planCsv() {
    const esc = v => '"' + String(v).replace(/"/g, '""') + '"';
    const body = planRows.map(r => r.map(esc).join(",")).join("\r\n");
    const url = URL.createObjectURL(new Blob(["\ufeff" + body], { type: "text/csv;charset=utf-8" }));
    const a = document.createElement("a"); a.href = url; a.download = "行動計劃表.csv"; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  function render() {
    const { P, U, out, c, rule } = last, ages = c.ages, a0 = ages[0];
    renderKpis();
    const x = ages, c1 = css("--c1"), c2 = css("--c2"), c3 = css("--c3"), c4 = css("--c4");
    const flip = out.flipAge, floorA = out.floorAge;
    const st = [];
    const s0 = P.start, endA = 99;
    const b1 = flip && flip < P.retire ? flip : P.retire, b2 = floorA && floorA > P.retire ? floorA : endA;
    st.push({ a: s0, b: b1, label: "累積期" });
    if (b1 < P.retire) st.push({ a: b1, b: P.retire, label: b1 === s0 ? "工作期（未累積）" : "高原期" });
    st.push({ a: P.retire, b: b2, label: "提領期" });
    if (b2 < endA) st.push({ a: b2, b: endA, label: "尾段" });
    for (let i = st.length - 1; i >= 0; i--) if (st[i].b - st[i].a < 1) st.splice(i, 1);   // drop zero-length stages (e.g. b=0: saving is negative from the start age)
    const snapS = key => snap && snap.ages[0] === a0 ? [{ x: snap.ages, y: snap[key], color: c4, dash: [6, 4], w: 2, name: "對照（中位）" }] : [];
    const band = (b, col) => [{ x, lo: b[0], hi: b[4], color: col, alpha: 0.12 }, { x, lo: b[1], hi: b[3], color: col, alpha: 0.25 }];
    drawChart("c1", { alive: out.alive, x0: a0, x1: endA, yfmt: v => wan(v), zero: true, vlines: [P.retire], stages: st, ymin: 0,
      series: [...band(c.W, c1), ...snapS("Wm"), { x, y: c.W[2], color: c1, w: 2.4, name: "資產中位數（萬）" }, { x, lo: c.W[1], hi: c.W[3], color: c1, name: "P25–P75（萬）" }, { x, lo: c.W[0], hi: c.W[4], color: c1, name: "P10–P90（萬）" }].filter(s => true) });
    const mo = v => v / 12;
    const pts = Object.entries(D.groups).map(([g, v]) => ({ x: v.age >= 65 ? 72 : v.age, y: v.cons / 12, name: g })).filter(p => p.x >= a0);
    drawChart("c2", { alive: out.alive, x0: a0, x1: endA, yfmt: v => fmt(v), zero: true, vlines: [P.retire], points: pts, ymin: 0,
      series: [...band(c.T.map(r => r.map(mo)), c1), ...snapS("Tm"),
        { x, y: c.T[2].map(mo), color: c1, w: 2.4, name: "你的模型（中位）" },
        { x, y: rule.T[2].map(mo), color: c2, w: 2, dash: [5, 3], name: S.ltc ? "傳統法則（中位，未含長照）" : "傳統法則（中位）" },
        { x, y: c.inc.map(mo), color: c3, w: 1.6, dash: [2, 3], name: "稅後收入" },
        { x, y: c.med.map((m, i) => (P.cmin * U + m) / 12), color: css("--ink2"), w: 1.3, dash: [2, 2], name: "安全網下限（最低生活＋醫療）" }, { x, y: c.med.map(mo), color: c4, w: 1.2, name: "自付醫療" }] });
    $("lg2").innerHTML = `<span><i style="background:${c1}"></i>模型消費中位數（帶：P25–P75／P10–P90）</span><span><i style="background:${c2}"></i>傳統法則</span><span><i style="background:${c3}"></i>稅後收入</span><span><i style="background:${css("--ink2")}"></i>安全網下限</span><span><i style="background:${c4}"></i>自付醫療／對照</span><span>◆ 主計總處同年齡層每位成人等值平均消費（65 歲以上為單一組，畫在 72 歲）</span>`;
    drawChart("c3", { alive: out.alive, x0: a0, x1: endA, yfmt: v => wan(v), zero: true, vlines: [P.retire],
      series: [...band(c.S, c1), ...snapS("Sm"), { x, y: c.S[2], color: c1, w: 2.4, name: "年投資中位數（萬）" }, { x, lo: c.S[1], hi: c.S[3], color: c1, name: "P25–P75（萬）" }] });
    // stages
    const mean = (arr, lo, hi) => { let s = 0, n = 0; for (let a = lo; a < hi; a++) { const v = arr[a - a0]; if (Number.isFinite(v)) { s += v; n++; } } return n ? s / n : NaN; };
    const sdesc = (a, b, name, col) => {
      const sMean = mean(c.S[2], a, b), endW = c.W[2][Math.min(b, endA) - a0], onNet = sMean < 0 && endW < 0.05 * U; // negative saving with ~no assets = covered by the safety net, not by selling assets
      return `<div style="background:${hexA(col, 0.1)}"><b>${name}　${a}–${b} 歲</b>月消費均 ${fmt(mean(c.T[2], a, b) / 12)} 元<br>${onNet ? "安全網補貼均 " + wan(-sMean) + " 萬／年（不是動用資產）" : "年投資均 " + wan(sMean) + " 萬／年"}<br>期末資產 ${wan(endW)} 萬</div>`;
    };
    $("stages").innerHTML = st.map((s, i) => sdesc(s.a, s.b, s.label, [c1, c2, c3, c4][i % 4])).join("");
    renderStress();
    renderPlan(st);
    // table
    const rows = []; for (let a = Math.ceil(a0 / 5) * 5; a <= 95; a += 5) {
      const i = a - a0, grp = Object.entries(D.groups).find(([g, v]) => (a < 30 ? v.age === 27 : a < 35 ? v.age === 32 : a < 40 ? v.age === 37 : a < 45 ? v.age === 42 : a < 55 ? v.age === 49.5 : a < 65 ? v.age === 59.5 : v.age === 72));
      rows.push(`<tr><td>${a}</td><td>${wan(c.W[2][i])}</td><td>${fmt(c.inc[i] / 12)}</td><td>${fmt(c.T[0][i] / 12)}</td><td><b>${fmt(c.T[2][i] / 12)}</b></td><td>${fmt(c.T[4][i] / 12)}</td><td>${wan(c.S[2][i])}</td><td>${wan(c.med[i])}</td><td>${fmt(rule.T[2][i] / 12)}</td><td>${grp ? fmt(grp[1].cons / 12) : "—"}</td></tr>`);
    }
    $("tbl").innerHTML = `<tr><th>年齡</th><th>資產中位（萬）</th><th>月收入（稅後）</th><th>月消費 P10</th><th>月消費 中位</th><th>月消費 P90</th><th>年投資中位（萬）</th><th>自付醫療（萬／年）</th><th>傳統法則月消費</th><th>主計總處同齡月消費</th></tr>` + rows.join("");
    $("c1").setAttribute("aria-label", `資產路徑：中位數 ${P.retire} 歲 ${wan(c.W[2][P.retire - a0])} 萬，高峰 ${out.peakAge} 歲 ${wan(out.peakW * U)} 萬`);
    $("c2").setAttribute("aria-label", `每月消費：65 歲中位數 ${fmt(c.T[2][65 - a0] / 12)} 元`);
    $("c3").setAttribute("aria-label", `年投資：中位數 ${P.retire - 1} 歲 ${wan(c.S[2][P.retire - 1 - a0])} 萬／年`);
    window._lastSnap = { ages: x, Wm: c.W[2], Tm: c.T[2].map(mo), Sm: c.S[2] };
  }

  // ---------- controls ----------
  const BASIC = ["incomeWork", "incomeRet", "retire", "start", "w0", "medMult", "muE", "ltc"];
  function ctlEl(k, label, mn, mx, step, type, help) {
    const w = document.createElement("div"); w.className = "ctl";
    if (type.startsWith("sel:")) {
      const opts = type.slice(4).split(",").map(o => o.split("="));
      w.innerHTML = `<label for="i_${k}"><span>${label}</span><span class="tag" data-tag="${k}"></span></label><select id="i_${k}" data-k="${k}">${opts.map(o => `<option value="${o[0]}">${o[1]}</option>`).join("")}</select>` + (help ? `<p class="hint">${help}</p>` : "");
    } else {
      w.innerHTML = `<label for="i_${k}"><span>${label}</span><span class="tag" data-tag="${k}"></span></label><div class="row"><input type="range" min="${mn}" max="${mx}" step="${step}" data-k="${k}" aria-label="${label}（滑桿）"><input id="i_${k}" type="number" inputmode="decimal" min="${mn}" max="${mx}" step="${step}" data-k="${k}">${META[k] && META[k][0] ? `<span class="unit">${META[k][0]}</span>` : ""}</div>` + (help ? `<p class="hint">${help}</p>` : "");
    }
    return w;
  }
  // Optional helper: the user types their own retirement income items (annual NT$); the sum is written into incomeRet.
  // No pension formulas here on purpose: the numbers come from the user's own statements (勞保局、勞退個人專戶試算等).
  function retBreakdown() {
    const d = document.createElement("details"); d.className = "fold"; d.id = "retBreak";
    const items = [["rbLabor", "勞保老年年金（元／年）"], ["rbPension", "勞退（月領或年金化，元／年）"], ["rbInvOut", "自己投資換算（元／年）：用下方小計算機帶入，或直接填"], ["rbOther", "其他固定收入（元／年）：租金、國民年金、公職年金等"]];
    // Small calculator (arithmetic only): monthly contribution (real NT$) compounded to retirement, then paid out as a level annuity over the payout years.
    // It never writes into the income by itself: the 帶入 button copies the result into the rbInvOut field.
    const inv = [["rbInvM", "每月投入（元）", "1000", "必填"], ["rbInvN", "投入年數", "1", "未填＝退休年齡 − 起始年齡"], ["rbInvR", "股票實質年報酬 %", "0.5", "未填＝上方「股票報酬」"], ["rbInvNom", "只知道名目報酬？填名目年報酬 %", "0.5", "選填；實質欄有填時以實質為準"], ["rbInvInf", "預期通膨 %／年", "0.25", "未填＝2；只在填名目報酬時用"], ["rbInvP", "退休後分幾年領完", "1", "未填＝領到 99 歲"]];
    const ctl = (k, l, st, ph, min) => `<div class="ctl"><label for="${k}"><span>${l}</span></label><input id="${k}" type="number" inputmode="decimal" min="${min}" step="${st}" placeholder="${ph}"></div>`;
    d.innerHTML = `<summary>用分項填寫退休收入（選填）</summary><p class="hint">自己填你查到的數字，會加總後填入上面的「退休後年收入」。勞保、勞退不幫你試算，請填勞保局、個人專戶的結果。</p>` +
      items.map(([k, l]) => ctl(k, l, 1000, "未填視為 0", 0)).join("") +
      `<div id="rbCalc" style="margin-top:8px;padding:6px 8px;border:1px dashed var(--grid);border-radius:6px"><h4 style="margin:0 0 2px;font-size:13px">小計算機：自己投資股票，換算成每年可領</h4><p class="hint"><b>只是算術，不是預測，也不保證。</b>每月固定投入、年複利累積到退休，再以年金公式（期末給付）把本金連本帶利平均領完。這筆要是<b>另外的投資</b>，不在上方「起始資產」裡，否則會重複計算；金額與報酬請用「實質」（已扣通膨），只知道名目報酬可填在下方。算完請按「帶入」，才會寫進上面的欄位。</p>` +
      inv.map(([k, l, st, ph]) => ctl(k, l, st, ph, k === "rbInvNom" ? -50 : 0)).join("") +
      `<p class="hint" id="rbInvMsg"></p><button type="button" id="rbInvGo" class="primary" disabled>帶入「自己投資換算」</button></div><p class="hint" id="rbMsg"></p>`;
    const val = k => d.querySelector("#" + k).value;
    let calc = null; // {pay} of the last valid calculator result
    const runCalc = () => {
      const m = +val("rbInvM") || 0, msg = d.querySelector("#rbInvMsg"), go = d.querySelector("#rbInvGo");
      calc = null; go.disabled = true;
      if (m <= 0) { msg.textContent = ""; return; }
      const N = Math.max(1, Math.round(val("rbInvN") !== "" ? +val("rbInvN") : S.retire - S.start));
      const n = Math.max(1, Math.round(val("rbInvP") !== "" ? +val("rbInvP") : 99 - S.retire));
      let r, rNote;
      if (val("rbInvR") !== "") { r = +val("rbInvR") / 100; rNote = `實質年報酬 ${r * 100}%`; }
      else if (val("rbInvNom") !== "") { const nom = +val("rbInvNom") / 100, inf = (val("rbInvInf") !== "" ? +val("rbInvInf") : 2) / 100; r = (1 + nom) / (1 + inf) - 1; rNote = `名目 ${(nom * 100)}% 扣通膨 ${(inf * 100)}% ＝實質 ${(r * 100).toFixed(2)}%`; }
      else { r = S.muE / 100; rNote = `實質年報酬 ${r * 100}%（沿用上方股票報酬）`; }
      if (!Number.isFinite(r) || r <= -0.99) { msg.textContent = "報酬率不合理，請重填。"; return; }
      const A = m * 12, f = (g, t) => Math.abs(g) < 1e-9 ? t : ((Math.pow(1 + g, t) - 1) / g);
      const FV = A * f(r, N);                                   // accumulated at retirement
      const pay = Math.abs(r) < 1e-9 ? FV / n : FV * r / (1 - Math.pow(1 + r, -n)); // level annual payout
      calc = { pay: Math.round(pay) }; go.disabled = false;
      msg.innerHTML = `每月投入 ${fmt(m)} 元、${N} 年、${rNote} → 退休時約累積 ${fmt(Math.round(FV))} 元，分 ${n} 年領＝每年 <b>${fmt(calc.pay)}</b> 元（每月約 ${fmt(Math.round(pay / 12))}）。本金領完就沒有了；報酬率只是假設，不是保證。`;
    };
    const upd = () => {
      const v = items.map(([k]) => val(k)); if (!v.some(x => x !== "")) { d.querySelector("#rbMsg").textContent = ""; return; }
      S.incomeRet = Math.round(v.reduce((a, x) => a + (+x || 0), 0)); syncControls(); schedule();
      d.querySelector("#rbMsg").innerHTML = `合計 ${fmt(S.incomeRet)} 元／年（每月約 ${fmt(Math.round(S.incomeRet / 12))}）。注意：預設值 ${fmt(DEF.incomeRet)} 含子女給付與自住房設算租金，所以只填年金時會比預設低很多，這是正常的；若你有自住房，可到進階參數的「房產」處理。`;
    };
    items.forEach(([k]) => d.querySelector("#" + k).addEventListener("input", upd));
    inv.forEach(([k]) => d.querySelector("#" + k).addEventListener("input", runCalc));
    d.querySelector("#rbInvGo").addEventListener("click", () => { if (!calc) return; d.querySelector("#rbInvOut").value = calc.pay; upd(); });
    return d;
  }
  function buildControls() {
    const root = $("controls"); root.innerHTML = "";
    const all = {}; CTL.forEach(([t, items]) => items.forEach(it => all[it[0]] = it));
    const basic = document.createElement("div"); basic.innerHTML = `<h3 style="margin:4px 0;font-size:14px">我的基本條件</h3>`;
    BASIC.forEach(k => {
      const el = ctlEl(...all[k]); basic.appendChild(el);
      if (k === "incomeRet") basic.appendChild(retBreakdown());
    });
    root.appendChild(basic);
    const adv = document.createElement("details"); adv.id = "adv"; adv.innerHTML = `<summary>進階參數（研究者模式）</summary><p class="hint">遺產動機 b 請用上方結論區的切換鈕；這裡也能微調。</p>`;
    CTL.forEach(([title, items]) => {
      const rest = items.filter(it => !BASIC.includes(it[0])); if (!rest.length) return;
      const d = document.createElement("details"); d.innerHTML = `<summary>${title}</summary>`;
      rest.forEach(it => d.appendChild(ctlEl(...it)));
      adv.appendChild(d);
    });
    root.appendChild(adv);
    root.querySelectorAll("[data-k]").forEach(el => el.addEventListener("input", () => {
      const k = el.dataset.k;
      if (el.type === "number" && el.value === "") return;
      const n = normalize({ [k]: el.value });
      if (n.notes.length) return; // half-typed or out-of-range number: wait for the box to lose focus (see bindClamp) instead of computing nonsense
      clampNotes = [];
      if (k === "incomeRet") clearRB();
      S[k] = n.S[k]; syncControls(); schedule();
    }));
    bindClamp(); syncControls();
  }
  function bindClamp() { // typed numbers are clamped when the box loses focus (not while typing, so a half-typed number is not rewritten)
    document.querySelectorAll('#controls input[type="number"][data-k]').forEach(el => el.addEventListener("change", () => {
      const k = el.dataset.k; if (el.value === "") { el.value = S[k]; return; }
      const n = normalize({ [k]: el.value }); if (!n.notes.length) return;
      clampNotes = n.notes; S[k] = n.S[k]; el.value = S[k]; if (k === "incomeRet") clearRB(); syncControls(); schedule();
    }));
  }
  function syncControls() {
    document.querySelectorAll("[data-k]").forEach(el => { const v = S[el.dataset.k]; if (document.activeElement !== el || el.type === "range") el.value = v; });
    document.querySelectorAll("[data-tag]").forEach(t => { const k = t.dataset.tag, ch = S[k] !== DEF[k]; t.className = "tag" + (ch ? " chg" : ""); t.textContent = ch ? "已改（預設 " + valStr(DEF[k]) + "）" : "預設"; });
  }
  $("impFile").addEventListener("change", e => { importSettings(e.target.files[0]); e.target.value = ""; });
  const MAIN_PRESETS = ["全國平均（基準）", "只領勞保年金", "55 歲退休", "醫療 ×2.5"];
  function clearRB() { document.querySelectorAll("#retBreak input").forEach(e => e.value = ""); for (const id of ["rbMsg", "rbInvMsg"]) { const m = $(id); if (m) m.textContent = ""; } const g = $("rbInvGo"); if (g) g.disabled = true; }
  function applyPreset(o) { S = normalize(o).S; clearRB(); syncControls(); schedule(); }
  function buildPresets() {
    const box = $("presets"); box.innerHTML = "";
    PRESETS.filter(([n]) => MAIN_PRESETS.includes(n)).forEach(([name, o]) => { const b = document.createElement("button"); b.textContent = name; b.onclick = () => applyPreset(o); box.appendChild(b); });
    const sel = document.createElement("select"); sel.className = "more"; sel.setAttribute("aria-label", "更多情境");
    sel.innerHTML = `<option value="">更多情境…</option>` + PRESETS.filter(([n]) => !MAIN_PRESETS.includes(n)).map(([n], i) => `<option value="${n}">${n}</option>`).join("");
    sel.onchange = () => { const f = PRESETS.find(([n]) => n === sel.value); if (f) applyPreset(f[1]); sel.value = ""; };
    box.appendChild(sel);
  }

  // ---------- sweep ----------
  // Sweep variables: [key, label, group, hardMin, hardMax, recMin, recMax, defFrom, defTo, unit, relevant metric keys (first = default), hint]
  // hard = values outside make no sense (the field is rewritten); rec = suggested range (outside: warning only, points drawn grey as extrapolation)
  const G_SIT = "我的處境", G_MKT = "市場假設", G_PREF = "模型偏好（敏感度，不是可選擇的決策）";
  const SWEEP = [
    ["retire", "退休年齡", G_SIT, 50, 75, 55, 70, 55, 70, "歲", ["exh", "c65", "retW", "floor", "gap", "bq"], "再工作幾年的效果"],
    ["incomeRet", "退休後年收入（元）", G_SIT, 0, 1500000, 150000, 600000, 150000, 600000, "元", ["exh", "floor", "c80", "gap", "bq"], "年金、勞退、其他固定收入的影響"],
    ["incomeWork", "工作期年所得（元）", G_SIT, 200000, 3000000, 400000, 1600000, 400000, 1600000, "元", ["retW", "c65", "exh"], "會一併改變單位，其他金額欄位不隨之縮放"],
    ["w0", "起始資產（元）", G_SIT, 0, 50000000, 0, 3000000, 0, 3000000, "元", ["retW", "c65", "exh"], ""],
    ["medMult", "醫療倍率", G_SIT, 0, 5, 0.5, 3, 0.5, 3, "倍", ["exh", "bq", "c80", "gap"], ""],
    ["shift", "多活幾年", G_SIT, -8, 15, -3, 8, -3, 8, "年", ["exh", "floor", "gap", "c80"], "長壽風險；正數＝比預期活得久"],
    ["cmin", "最低生活消費（元）", G_SIT, 50000, 800000, 120000, 400000, 120000, 400000, "元", ["gap", "exh", "c80"], ""],
    ["house", "房產變現（元）", G_SIT, 0, 50000000, 0, 12000000, 0, 12000000, "元", ["exh", "bq", "c80"], "在變現年齡一次轉成現金"],
    ["taxWork", "工作期稅負 %", G_SIT, 0, 50, 0, 25, 0, 25, "%", ["retW", "c65"], "效果通常很小，易被抽樣雜訊蓋過"],
    ["ltcCost", "長照年費用（元）", G_SIT, 0, 3000000, 0, 600000, 0, 600000, "元", ["bq", "exh", "retW", "c80"], "掃描時自動納入長照；長照為未驗證的示意情境"],
    ["muE", "股票報酬 %", G_MKT, -2, 10, 0, 6, 0, 6, "%", ["exh", "c65", "retW", "bq"], "這是市場假設，不是你能選的"],
    ["sdE", "股票波動 %", G_MKT, 5, 40, 10, 30, 10, 30, "%", ["exh", "retW", "c65"], ""],
    ["gamma", "風險趨避 γ", G_PREF, 0.5, 6, 1, 3, 1, 3, "", ["c65", "c80", "exh"], "γ 無法由資料識別（1–2 配適一樣好）；只看結論對它有多敏感"],
    ["b", "遺產動機 b", G_PREF, 0, 100, 0, 50, 0, 40, "", ["bq", "c65", "exh", "retW"], "b 高、消費低是偏好差異，不是對錯"],
    ["beta", "時間偏好 β", G_PREF, 0.9, 1, 0.95, 1, 0.95, 1, "", ["c65", "retW", "bq"], ""],
    ["memory", "記憶紅利", G_PREF, 0, 2, 0, 1, 0, 1, "", ["c65", "c80", "retW"], "年輕時享樂的額外權重；預設 0.3，合理範圍 0–1"],
  ];
  const SW_NOTE = { "muE:retW": "股票報酬越高資產越多，是機械結果，只反映假設，不是「多買股票就好」的建議", "muE:bq": "同上：只反映報酬假設", "gamma:life": "期望值不含效用，γ 越高期望消費越低但不等於較差" };
  const METRICS = [
    ["retW", "退休時資產（萬）", (o, U, P) => o.retW * U / 1e4, v => v.toFixed(0)],
    ["peak", "資產高峰年齡", (o) => o.peakAge, v => v.toFixed(0)],
    ["c65", "65 歲月消費（元）", (o, U) => o.T[2][Math.max(65 - o.ages[0], 0)] * U / 12, v => fmt(v)],
    ["c80", "80 歲月消費（元）", (o, U) => o.T[2][80 - o.ages[0]] * U / 12, v => fmt(v)],
    ["exh", "退休後需靠安全網的機率", o => o.exhaustRate * 100, v => v.toFixed(1) + "%"],
    ["floor", "資產見底中位年齡", o => o.floorAge || NaN, v => Number.isFinite(v) ? v.toFixed(0) : "未見底"],
    ["bq", "遺產中位數（萬）", (o, U) => o.bqMedian * U / 1e4, v => v.toFixed(0)],
    ["life", "終身消費期望（萬）", (o, U) => o.lifeCons * U / 1e4, v => v.toFixed(0)],
    ["gap", "靠安全網補足的平均年數", o => o.gapYears, v => v.toFixed(1)],
  ];
  let swRes = null;
  const mIdx = k => METRICS.findIndex(m => m[0] === k);
  function buildSweepUI() {
    const groups = [G_SIT, G_MKT, G_PREF];
    $("swVar").innerHTML = groups.map(g => `<optgroup label="${g}">` + SWEEP.map((s, i) => s[2] === g ? `<option value="${i}">${s[1]}</option>` : "").join("") + "</optgroup>").join("");
    const cur = () => SWEEP[+$("swVar").value];
    const fillMetrics = keepKey => {
      const s = cur(), rel = s[10], other = METRICS.map(m => m[0]).filter(k => !rel.includes(k));
      const opt = k => `<option value="${mIdx(k)}">${METRICS[mIdx(k)][1]}</option>`;
      $("swMetric").innerHTML = `<optgroup label="建議（與這個變數相關）">${rel.map(opt).join("")}</optgroup><optgroup label="其他（可能沒有明顯關係）">${other.map(opt).join("")}</optgroup>`;
      $("swMetric").value = String(mIdx(keepKey && keepKey !== "" ? keepKey : rel[0]));
    };
    const notes = () => {
      const s = cur(), mk = METRICS[+$("swMetric").value][0], t = [];
      if (s[2] === G_PREF) t.push("這是由 7 個年齡層消費配適出的偏好參數，下面是「結論對它有多敏感」，不是你可以選擇的決策。");
      if (s[11]) t.push(s[11] + "。");
      if (SW_NOTE[s[0] + ":" + mk]) t.push(SW_NOTE[s[0] + ":" + mk] + "。");
      if (!s[10].includes(mk)) t.push("這個指標與所選變數的關係不明顯，圖可能很平或只剩抽樣雜訊。");
      $("swHint").innerHTML = t.join(" ");
    };
    const check = () => {
      const s = cur(), f = $("swFrom"), t = $("swTo"), n = $("swN"), msg = [];
      [f, t].forEach(el => { const v = +el.value; if (!Number.isFinite(v) || el.value === "") { el.value = s[el === f ? 7 : 8]; msg.push("已還原預設"); } else if (v < s[3] || v > s[4]) { el.value = Math.min(Math.max(v, s[3]), s[4]); msg.push(`範圍已限制在 ${s[3]}–${s[4]}`); } });
      const nn = Math.round(+n.value); const n2 = Math.max(3, Math.min(11, Number.isFinite(nn) ? nn : 7)); if (n2 !== +n.value) { n.value = n2; msg.push(`點數限制在 3–11，已改為 ${n2}`); }
      const lo = Math.min(+f.value, +t.value), hi = Math.max(+f.value, +t.value), out = lo < s[5] || hi > s[6];
      [f, t].forEach(el => el.style.outline = out && (+el.value < s[5] || +el.value > s[6]) ? "2px solid #d9a400" : "");
      $("swWarn").textContent = (msg.length ? msg.join("；") + "。" : "") + (out ? `超出建議範圍 ${s[5]}–${s[6]}${s[9] ? " " + s[9] : ""}，超出的點會以灰色顯示，結果可能不具解讀意義。` : "");
    };
    const setr = () => { const s = cur(); $("swFrom").value = s[7]; $("swTo").value = s[8]; $("swN").value = 7; fillMetrics(); notes(); check(); };
    $("swVar").onchange = setr; setr();
    ["swFrom", "swTo", "swN"].forEach(id => $(id).onchange = check);
    $("swMetric").onchange = () => { notes(); swRes && drawSweep(); };
    $("btnSweep").onclick = () => { check(); runSweep(); };
  }
  let sweepTok = 0, rangeTok = 0;
  function runSweep() {
    const s = SWEEP[+$("swVar").value], from = +$("swFrom").value, to = +$("swTo").value, n = Math.max(3, Math.min(11, Math.round(+$("swN").value) || 7));
    const vals = Array.from({ length: n }, (_, i) => from + (to - from) * i / (n - 1));
    $("btnSweep").disabled = true; $("swMsg").textContent = `計算中（${vals.length} 點同時）…`;
    DWZ_POOL.cancel("sweep");
    const tok = ++sweepTok, S2s = vals.map(v => Object.assign({}, S, s[0] === "ltcCost" ? { ltc: 1 } : {}, { [s[0]]: ["retire", "shift", "house"].includes(s[0]) || v > 100 ? Math.round(v) : +v.toFixed(3) }));
    Promise.all(S2s.map(S2 => DWZ_POOL.run({ P: buildP(S2), N: 1500, seed: 7 }, "sweep"))).then(outs => {
      if (tok !== sweepTok) return;
      const res = outs.map((o, i) => ({ v: S2s[i][s[0]], o, U: S2s[i].incomeWork }));
      swRes = { key: s[0], label: s[1], sw: s, vals, res }; $("btnSweep").disabled = false; drawSweep();
    }).catch(e => { console.error(e); $("btnSweep").disabled = false; $("swMsg").textContent = "計算失敗"; });
  }
  function drawSweep() {
    const m = METRICS[+$("swMetric").value], x = swRes.res.map(r => r.v);
    const y = swRes.res.map(r => m[2](r.o, r.U));
    const sw = swRes.sw, outside = x.map(v => v < sw[5] - 1e-9 || v > sw[6] + 1e-9), nNaN = y.filter(v => !Number.isFinite(v)).length, nOut = outside.filter(Boolean).length;
    $("swMsg").textContent = `完成｜x 軸：${swRes.label}${sw[9] ? "（" + sw[9] + "）" : ""}` + (nOut ? `｜灰色＝超出建議範圍（外推，無經驗依據）` : "") + (nNaN ? `｜${nNaN}/${y.length} 點${m[0] === "floor" ? "未見底" : "無值"}` : "");
    // chart over index; tick labels are drawn below the canvas through the table instead
    const cv = $("c4"), dpr = window.devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight;
    if (!W || !H) return;
    cv.width = W * dpr; cv.height = H * dpr; const g = cv.getContext("2d"); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    const L = 62, R = 20, T = 14, B = 34, pw = W - L - R, ph = H - T - B;
    const fin = y.filter(Number.isFinite); let lo = fin.length ? Math.min(...fin) : 0, hi = fin.length ? Math.max(...fin) : 1; if (lo === hi) { lo -= 1; hi += 1; } const pad = (hi - lo) * .12; lo -= pad; hi += pad;
    const X = i => L + (x.length === 1 ? pw / 2 : i / (x.length - 1) * pw), Y = v => T + ph - (v - lo) / (hi - lo) * ph;
    g.font = "11.5px sans-serif"; g.textBaseline = "middle";
    niceTicks(lo, hi, 4).forEach(v => { g.strokeStyle = css("--grid"); g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(W - R, Y(v)); g.stroke(); g.fillStyle = css("--ink2"); g.textAlign = "right"; g.fillText(m[3](v), L - 6, Y(v)); });
    g.textAlign = "center"; g.textBaseline = "top"; x.forEach((v, i) => { g.fillStyle = css("--ink2"); g.fillText(Math.abs(v) >= 1000 ? fmt(v) : String(+(+v).toFixed(2)), X(i), H - B + 8); });
    g.lineWidth = 2.4; for (let i = 1; i < y.length; i++) { if (!Number.isFinite(y[i]) || !Number.isFinite(y[i - 1])) continue; const ext = outside[i] || outside[i - 1]; g.strokeStyle = ext ? css("--ink2") : css("--c1"); g.setLineDash(ext ? [5, 4] : []); g.beginPath(); g.moveTo(X(i - 1), Y(y[i - 1])); g.lineTo(X(i), Y(y[i])); g.stroke(); } g.setLineDash([]);
    y.forEach((v, i) => { if (!Number.isFinite(v)) { g.fillStyle = css("--ink2"); g.textAlign = "center"; g.textBaseline = "bottom"; g.fillText(m[0] === "floor" ? "未見底" : "無值", X(i), T + ph - 4); return; } g.fillStyle = outside[i] ? css("--ink2") : css("--c1"); g.strokeStyle = css("--panel"); g.lineWidth = 2; g.beginPath(); g.arc(X(i), Y(v), 4.5, 0, 6.3); g.stroke(); g.fill(); g.fillStyle = css("--ink"); g.textAlign = "center"; g.textBaseline = "bottom"; g.fillText(m[3](v), X(i), Y(v) - 8); });
    const head = `<tr><th>${swRes.label}</th>${METRICS.map(mm => `<th>${mm[1]}</th>`).join("")}</tr>`;
    $("swTbl").innerHTML = head + swRes.res.map(r => `<tr><td>${Math.abs(r.v) >= 1000 ? fmt(r.v) : r.v}</td>${METRICS.map(mm => `<td>${mm[3](mm[2](r.o, r.U))}</td>`).join("")}</tr>`).join("");
  }

  // ---------- parameter-uncertainty range ----------
  function runRange() {
    const near = (DWZ_FIT.near || []); if (!near.length) { $("rangeMsg").textContent = "沒有近似最佳參數組"; return; }
    const res = []; $("btnRange").disabled = true;
    const step = i => {
      if (i >= near.length) {
        $("btnRange").disabled = false; $("rangeMsg").textContent = `完成（${near.length} 組）`;
        const rg = (f, fmtf) => { const v = res.map(f); return fmtf(Math.min(...v)) + " – " + fmtf(Math.max(...v)); };
        const U = S.incomeWork;
        $("rangeOut").innerHTML = `<table><tr><th>指標</th><th>範圍（${near.length} 組參數）</th><th>目前設定</th></tr>
          <tr><td>65 歲每月消費（中位）</td><td>${rg(r => r.o.T[2][65 - r.o.ages[0]] * U / 12, fmt)} 元</td><td>${fmt(last.c.T[2][65 - last.c.ages[0]] / 12)} 元</td></tr>
          <tr><td>退休時資產（中位）</td><td>${rg(r => r.o.retW * U, wan)} 萬</td><td>${wan(last.out.retW * U)} 萬</td></tr>
          <tr><td>退休後需靠安全網的機率</td><td>${rg(r => r.o.exhaustRate, pctf)}</td><td>${pctf(last.out.exhaustRate)}</td></tr>
          <tr><td>遺產中位數</td><td>${rg(r => r.o.bqMedian * U, wan)} 萬</td><td>${wan(last.out.bqMedian * U)} 萬</td></tr></table>
          <p class="hint">各組的 γ 在 1–2、b 在 20–50、β 在 0.98–1.0、股票報酬在 1–3%，對 7 個年齡層消費的配適誤差都相差不到 0.02（求解有雜訊，0.01 內的差異不可區分）。你把 b 設成 0 時，各組也固定 b=0。範圍只反映偏好參數的不確定，不含模型結構、資料與市場風險。</p>`;
        return;
      }
    };
    $("rangeMsg").textContent = `計算中（${near.length} 組同時）…`;
    DWZ_POOL.cancel("range");
    const tok = ++rangeTok;
    Promise.all(near.map(n => DWZ_POOL.run({ P: buildP(Object.assign({}, S, { gamma: n.gamma, beta: n.beta, muE: n.muE, b: S.b === 0 ? 0 : n.b })), N: 1500, seed: 7 }, "range"))).then(outs => {
      if (tok !== rangeTok) return;
      outs.forEach(o => res.push({ o })); step(near.length);
    }).catch(e => { console.error(e); $("btnRange").disabled = false; $("rangeMsg").textContent = "計算失敗"; });
  }
  $("btnRange").onclick = runRange;
  // user manual (rendered into the page at build time from docs/ntd_dashboard_manual.md)
  (function () {
    const dlg = $("manualDlg"); if (!dlg) return;
    const body = $("manualBody");
    // 欄位一覽: generated from CTL + DEF + META, so it cannot drift from the controls
    const esc = t => String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    function fieldTable() {
      const rows = []; CTL.forEach(([grp, items]) => items.forEach(([k, label, mn, mx, , type, help]) => {
        const m = META[k] || ["", "", ""], isSel = String(type).startsWith("sel:"), sel = isSel ? String(type).slice(4).split(",").map(o => o.split("=")) : null;
        const def = isSel ? (sel.find(o => o[0] === String(DEF[k])) || [0, DEF[k]])[1] : valStr(DEF[k]), rng = isSel ? sel.map(o => o[1]).join("／") : valStr(mn) + "–" + valStr(mx);
        rows.push(`<tr><td>${esc(label)}<br><span class="note">${esc(grp)}</span></td><td>${esc(m[0] || "—")}</td><td>${esc(m[1] || "—")}</td><td>${esc(m[2] || "—")}</td><td>${esc(def)}</td><td>${esc(rng)}</td><td>${esc(help || "")}</td></tr>`);
      }));
      return `<h3 id="mn-fields">欄位一覽（由程式自動產生）</h3><p>每個輸入欄的單位、價格口徑、性質、預設值、可輸入範圍與說明。<b>口徑「實質」＝今天的新台幣（已扣通膨）</b>。性質：你的狀況＝你自己的數字；官方資料＝預設取自統計；假設值＝模型假設；配適值＝由消費資料配適、未必是你的偏好；示意（未驗證）＝來源待查；對照組＝只用在傳統法則對照。</p><div class="scroll"><table><tr><th>欄位</th><th>單位</th><th>口徑</th><th>性質</th><th>預設</th><th>範圍</th><th>說明</th></tr>${rows.join("")}</table></div>`;
    }
    const open = anchor => {
      if (body.children.length && !$("mn-fields")) body.insertAdjacentHTML("beforeend", fieldTable());
      if (!body.children.length) { body.innerHTML = "<p>這個版本沒有內嵌說明書。請開啟 <code>dwz_dashboard.html</code>（單檔版，內含說明書），或閱讀 <code>docs/ntd_dashboard_manual.md</code>。</p>"; }
      if (!dlg.open) { if (dlg.showModal) dlg.showModal(); else dlg.setAttribute("open", ""); }
      if (anchor) { const t = document.getElementById(anchor); if (t) t.scrollIntoView(); } else body.scrollTop = 0;
    };
    const close = () => { if (dlg.close) dlg.close(); else dlg.removeAttribute("open"); };
    $("btnPlanCsv").onclick = planCsv; $("btnPlanPrint").onclick = () => { document.body.classList.add("printplan"); window.print(); setTimeout(() => document.body.classList.remove("printplan"), 500); };
    $("btnManual").onclick = () => open(); $("btnManual2").onclick = () => open(); $("manualClose").onclick = close;
    dlg.querySelectorAll(".mnav a").forEach(a => a.addEventListener("click", e => { e.preventDefault(); const t = document.getElementById(a.dataset.mn); if (t) t.scrollIntoView(); }));
    dlg.addEventListener("click", e => { if (e.target === dlg) close(); });
    document.addEventListener("keydown", e => { if ((e.key === "?" || e.key === "？") && !/^(INPUT|TEXTAREA|SELECT)$/.test((e.target.tagName || ""))) { e.preventDefault(); dlg.open ? close() : open(); } });
  })();

  // ---------- init ----------
  $("about").innerHTML = `<p><b>資料：</b>主計總處 114 年家庭收支調查（附表 3 依戶長年齡、統計表 6 依所得五分位）、內政部 113 年簡易生命表。戶的數字以 人數<sup>0.5</sup> 換算成「每位成人等值」。</p>
  <p><b>模型：</b>與 die_with_zero_model.py 相同的動態規劃（狀態＝財富，決策＝消費與股票比重），差別是所得依全國年齡曲線、必要消費與醫療用新台幣資料、輸出以新台幣顯示。為了在瀏覽器即時計算，格點與情境數較少（約 110×40×80），結果與 Python 版略有差異（見 REPRODUCE／docs/ntd_dashboard.md）。</p>
  <p><b>限制：</b>家庭調查是橫斷面，戶長年齡只是個人年齡的代理；沒有財富資料，起始資產與報酬為假設；65 歲以上只有單一組；不含長照失能、配偶子女、借貸與所得波動；付不出來的醫療由安全網免費吸收。所有金額是實質（今天的新台幣）。教育與研究用途，非投資建議。</p>`;
  buildControls(); buildPresets(); buildSweepUI(); ["c1", "c2", "c3"].forEach(bindHover);
  $("btnSnap").onclick = () => { if (window._lastSnap) { snap = window._lastSnap; render(); } };
  $("btnClear").onclick = () => { snap = null; render(); };
  $("btnReset").onclick = () => { S = Object.assign({}, DEF); snap = null; clearRB(); syncControls(); schedule(); };
  const redraw = (() => { let q = 0; return () => { if (q) return; q = requestAnimationFrame(() => { q = 0; if (last) { render(); if (swRes) drawSweep(); } }); }; })();
  window.addEventListener("resize", () => { if (wfDraw && $("c5")) wfDraw(); });
  if (window.ResizeObserver) { const ro = new ResizeObserver(redraw); ["c1", "c2", "c3", "c4"].forEach(id => ro.observe($(id))); } else window.addEventListener("resize", redraw);
  document.querySelectorAll("details.fold").forEach(d => d.addEventListener("toggle", redraw));
  $("fab").onclick = () => { const up = $("fab").dataset.up === "1"; (up ? $("hero") : $("panel")).scrollIntoView({ behavior: "smooth", block: "start" }); };
  addEventListener("scroll", () => { const f = $("fab"), r = $("panel").getBoundingClientRect(); const up = r.top < innerHeight * 0.6; f.dataset.up = up ? "1" : "0"; f.textContent = up ? "↑ 回到結果" : "↓ 調整參數"; }, { passive: true });
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => { if (last) { render(); if (swRes) drawSweep(); } });
  window.DWZ_APP = { get S() { return S; }, set S(v) { S = v; }, buildP, run, get last() { return last; } };
  run();
})();
