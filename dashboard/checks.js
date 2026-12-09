// DOM-free regression checks for engine.js (shared by test.html in the browser and run_checks.js in node / CI).
// dwzChecks() returns [{sec, name, ok, detail}]. Python references: golden.js (core model) and golden_ltc.js (LTC scenario), nS=600 + moment matching, two solve seeds.
function dwzChecks() {
  const { DEF, buildP } = DWZ_PARAMS, G = DWZ_GOLDEN, GL = typeof DWZ_GOLDEN_LTC !== "undefined" ? DWZ_GOLDEN_LTC : null, R = [];
  const rec = (sec, name, ok, detail) => R.push({ sec, name, ok: !!ok, detail: detail || "" });
  const pc = x => (x * 100).toFixed(1) + "%";
  // ---- 0. field registry: every control has unit / basis / kind, money and return fields say 實質, and no DEF key is left without a control ----
  { const { CTL, META } = DWZ_PARAMS, ks = []; CTL.forEach(([t, its]) => its.forEach(x => ks.push(x[0])));
    const noMeta = ks.filter(k => !META[k] || !META[k][2]), metaOnly = Object.keys(META).filter(k => !ks.includes(k));
    rec("欄位登記表", "每個控制項都有登記（性質）；登記表沒有多餘的鍵", noMeta.length === 0 && metaOnly.length === 0, noMeta.concat(metaOnly).join(",") || ks.length + " 欄");
    const bad = ks.filter(k => META[k] && /元|%／年/.test(META[k][0]) && ["muE", "muB", "incomeWork", "incomeRet", "w0", "house", "cmin", "medWork", "med65", "medK", "ltcCost"].includes(k) && META[k][1] !== "實質");
    rec("欄位登記表", "金額與報酬欄（實質口徑）都標了「實質」", bad.length === 0, bad.join(","));
    const noCtl = Object.keys(DEF).filter(k => !ks.includes(k));
    rec("欄位登記表", "DEF 的鍵都有控制項（內部參數 hfloor 除外）", noCtl.every(k => k === "hfloor"), noCtl.join(","));
  }
  // ---- 1. golden: core model vs Python ----
  G.cases.forEach(c => {
    const S = Object.assign({}, DEF, { netPen: 0 }, c.over), P = buildP(S), U = S.incomeWork, o = DWZ.run(P, 4000, 7, null), a0 = o.ages[0];
    G.ages.filter(a => a >= a0).forEach(a => {
      const py = c.py.map(r => r.ages[a]), mc = (py[0][0] + py[1][0]) / 2, mw = (py[0][1] + py[1][1]) / 2;
      const js = [o.T[2][a - a0] * U / 12, o.W[2][a - a0] * U / 1e4];
      const sc = Math.abs(py[0][0] - py[1][0]) / mc, sw = Math.abs(py[0][1] - py[1][1]) / Math.max(mw, 1), dc = js[0] / mc - 1, dw = js[1] / mw - 1;
      rec("golden：" + c.name, a + " 歲月消費", Math.abs(dc) <= Math.max(0.08, 2 * sc), `JS ${js[0].toFixed(0)}｜Python ${py[0][0].toFixed(0)}/${py[1][0].toFixed(0)}｜${pc(dc)}`);
      rec("golden：" + c.name, a + " 歲資產", Math.abs(dw) <= Math.max(0.25, 2 * sw) || Math.abs(js[1] - mw) < 15, `JS ${js[1].toFixed(0)}｜Python ${py[0][1].toFixed(0)}/${py[1][1].toFixed(0)}｜${pc(dw)}`);
    });
    const ex = c.py.map(r => r.exhaust), exm = (ex[0] + ex[1]) / 2, exd = o.exhaustRate - exm, bq = c.py.map(r => r.bq), bqm = (bq[0] + bq[1]) / 2, bqj = o.bqMedian * U / 1e4;
    rec("golden：" + c.name, "退休後見底率", Math.abs(exd) <= Math.max(0.06, 2 * Math.abs(ex[0] - ex[1])), `JS ${pc(o.exhaustRate)}｜Python ${pc(ex[0])}/${pc(ex[1])}`);
    rec("golden：" + c.name, "遺產中位（萬）", Math.abs(bqj - bqm) <= Math.max(0.25 * bqm, 15, 2 * Math.abs(bq[0] - bq[1])), `JS ${bqj.toFixed(0)}｜Python ${bq[0].toFixed(0)}/${bq[1].toFixed(0)}`);
  });
  // ---- 2. properties ----
  const S0 = Object.assign({}, DEF), M = DWZ.solve(DWZ.makeModel(buildP(S0)));
  let anyDrop = 0, bigDrop = 0, total = 0; const cm = M.P.cmin;
  for (let ia = 0; ia < M.n; ia++) for (let i = 1; i < M.nW; i++) {
    total++; const d = M.cpol[ia][i - 1] - M.cpol[ia][i], step = Math.max(M.Wg[i] - cm, 0) * (M.P.cpow || 1) / (M.nC - 1); /* largest gap of the power-spaced consumption options */
    if (d > 1e-9) { anyDrop++; if (d > 1.5 * step + 1e-9) bigDrop++; }
  }
  rec("性質", `消費政策對現金單調不減（任何下降 ${anyDrop}/${total} 格是消費檔位跳動；下降超過 1.5 檔距的 ${bigDrop} 格）`, bigDrop === 0, bigDrop + " 格");
  const edge = DWZ.run(buildP(Object.assign({}, DEF, { w0: 0, incomeRet: 0 })), 500, 3, null);
  rec("性質", "零資產、零退休收入不產生 NaN", Number.isFinite(edge.exhaustRate) && Number.isFinite(edge.T[2][10]));
  const base = DWZ.run(buildP(S0), 3000, 7, null), p2 = DWZ.run(buildP(Object.assign({}, S0, { w0: S0.w0 * 3 })), 3000, 7, null);
  rec("性質", "起始資產加 3 倍，退休時資產中位數不下降", p2.retW >= base.retW, (base.retW * S0.incomeWork / 1e4).toFixed(0) + " → " + (p2.retW * S0.incomeWork / 1e4).toFixed(0) + " 萬");
  const det = DWZ.run(buildP(S0), 3000, 7, null);
  rec("性質", "同一種子結果可重現", det.retW === base.retW && det.exhaustRate === base.exhaustRate);
  // ---- 3. LTC properties ----
  const off0 = base, offX = DWZ.run(buildP(Object.assign({}, S0, { ltc: 0, ltcCost: 999999 })), 3000, 7, null);
  rec("長照性質", "長照關閉時結果與未加長照時逐位相同（忽略長照參數）", JSON.stringify(off0) === JSON.stringify(offX));
  const L1 = DWZ.run(buildP(Object.assign({}, S0, { ltc: 1 })), 4000, 7, null), lt = L1.ltc;
  rec("長照性質", "模擬中一生用到長照的比例貼近目標 16.47%（±2.5 個百分點）", Math.abs(lt.everCare - lt.targetEver) < 0.025 && Math.abs(lt.targetEver - 0.1647) < 1e-3, pc(lt.everCare) + "（目標 " + pc(lt.targetEver) + "）");
  const Lz = DWZ.run(buildP(Object.assign({}, S0, { ltc: 1, ltcCost: 0, ltcMort: 1 })), 3000, 7, null);
  const dz = Math.abs(Lz.retW / off0.retW - 1), dc0 = Math.abs(Lz.T[2][40] / off0.T[2][40] - 1);
  rec("長照性質", "費用 0、死亡倍數 1 時與關閉相近（退休資產、65 歲消費差 < 6%）", dz < 0.06 && dc0 < 0.06, `資產 ${pc(dz)}、消費 ${pc(dc0)}`);
  const Lh = DWZ.run(buildP(Object.assign({}, S0, { ltc: 1, ltcCost: 400000 })), 3000, 7, null), u = S0.incomeWork / 1e4;
  rec("長照性質", "長照費用越高，遺產中位數不增加", Lh.bqMedian <= L1.bqMedian * 1.02 && L1.bqMedian <= off0.bqMedian * 1.02, [off0, L1, Lh].map(o => (o.bqMedian * u).toFixed(0)).join(" → ") + " 萬");
  const Lt = DWZ.run(buildP(Object.assign({}, S0, { ltc: 1, ltcTarget: 30 })), 3000, 7, null);
  rec("長照性質", "需要長照的機率越高，終身長照費用平均越高", Lt.ltc.costMean > L1.ltc.costMean, (L1.ltc.costMean * u).toFixed(1) + " → " + (Lt.ltc.costMean * u).toFixed(1) + " 萬");
  const Lf = DWZ.run(buildP(Object.assign({}, S0, { ltc: 1 })), 3000, 7, null), Lg = DWZ.run(buildP(Object.assign({}, S0, { ltc: 1 })), 3000, 7, null);
  rec("長照性質", "長照開啟：同一種子可重現、數值皆有限", JSON.stringify(Lf.ltc) === JSON.stringify(Lg.ltc) && Number.isFinite(Lf.retW) && Number.isFinite(Lf.exhaustRate));
  // ---- 4. LTC golden: on/off pairs vs the independent Python implementation ----
  if (GL) GL.cases.forEach(c => {
    const over = c.over === "q1" ? (() => { const D = DWZ_DATA, q = D.quintile, k = Object.keys(q)[0]; let t = 0, n = 0; D.ages.forEach((ag, i) => { if (ag >= 30 && ag <= 64) { t += D.profile.disp_income[i]; n++; } }); const NA = D.income_mean / (t / n), inc = Math.round(q[k].disp * NA); return { incomeWork: inc, incomeRet: Math.round(inc * DWZ_DATA.ret_income / DWZ_DATA.income_mean), w0: Math.round(0.3 * inc) }; })() : c.over;
    const S = Object.assign({}, DEF, { netPen: 0 }, over), U = S.incomeWork, a0 = S.start, i65 = Math.max(65, a0) - a0;
    const off = DWZ.run(buildP(S), 4000, 7, null), on = DWZ.run(buildP(Object.assign({}, S, { ltc: 1, ltcCost: c.cost })), 4000, 7, null);
    const js = { off: { retW: off.retW, c65: off.T[2][i65], bq: off.bqMedian, exh: off.exhaustRate }, on: { retW: on.retW, c65: on.T[2][i65], bq: on.bqMedian, exh: on.exhaustRate, ever: on.ltc.everCare, costMean: on.ltc.costMean } };
    const avg = (k, s) => (c.py[0][s][k] + c.py[1][s][k]) / 2, spread = (k, s) => Math.abs(c.py[0][s][k] - c.py[1][s][k]) / Math.max(Math.abs(avg(k, s)), 1e-9);
    const rel = (k, s, tol, label) => { const av = avg(k, s), d = Math.abs(av) < 1e-3 ? js[s][k] - av : js[s][k] / av - 1; /* near-zero Python value: compare absolute difference (units of U) */ rec("長照 golden：" + c.name, `${s === "on" ? "含長照" : "不含長照"} ${label}`, Math.abs(d) <= Math.max(tol, 2 * spread(k, s)), `JS ${(js[s][k] * U / (k === "c65" ? 12 : 1e4)).toFixed(0)}｜Python ${(avg(k, s) * U / (k === "c65" ? 12 : 1e4)).toFixed(0)}｜${pc(d)}`); };
    rel("c65", "off", 0.08, "65 歲月消費"); rel("c65", "on", 0.08, "65 歲月消費"); rel("retW", "on", 0.12, "退休時資產"); rel("bq", "on", 0.2, "遺產中位"); rel("costMean", "on", 0.25, "全體平均終身長照費");
    const de = js.on.ever - avg("ever", "on"); rec("長照 golden：" + c.name, "一生用到長照比例", Math.abs(de) <= 0.025, `JS ${pc(js.on.ever)}｜Python ${pc(avg("ever", "on"))}`);
    const dJ = js.on.retW / js.off.retW - 1, dP = avg("retW", "on") / avg("retW", "off") - 1;
    rec("長照 golden：" + c.name, "長照對退休資產的相對影響（含/不含）", Math.abs(dJ - dP) <= 0.06, `JS ${pc(dJ)}｜Python ${pc(dP)}`);
  });
  // ---- 5. numerical convergence: refining the grids must not move the answer (audit: docs/ntd_dashboard.md) ----
  const conv = [["基準", {}], ["高資產（所得 60 萬、期初 100 萬、股票 5%）", { incomeWork: 600000, w0: 1000000, muE: 5 }], ["b=0", { b: 0 }], ["含長照", { ltc: 1 }]];
  conv.forEach(([nm, over]) => {
    const S = Object.assign({}, DEF, over), U = S.incomeWork, run = ex => { const P = buildP(S); Object.assign(P, ex); const o = DWZ.run(P, 4000, 7, null); return { o, a0: o.ages[0] }; };
    const A = run({}), B = run({ nW: 400, nC: 160, wmax: 480 }), g = (r, a) => r.o.T[2][a - r.a0] * U / 12, w = (r, a) => r.o.W[2][a - r.a0] * U / 1e4;
    [45, 65, 85].forEach(a => { const d = g(A, a) / g(B, a) - 1; rec("數值收斂：" + nm, a + " 歲月消費（格點加密一倍）", Math.abs(d) <= 0.03, `${g(A, a).toFixed(0)} → ${g(B, a).toFixed(0)}｜${pc(d)}`); });
    if (S.b > 0) [65, 85].forEach(a => { const d = w(A, a) / w(B, a) - 1; rec("數值收斂：" + nm, a + " 歲資產（格點加密一倍）", Math.abs(d) <= 0.03, `${w(A, a).toFixed(0)} → ${w(B, a).toFixed(0)}｜${pc(d)}`); });
  });
  // ---- 6. stress test (forced bad equity returns after retirement) ----
  [["核心模型", {}], ["含長照", { ltc: 1 }]].forEach(([nm, over]) => {
    const S = Object.assign({}, DEF, over), P = buildP(S), st = { years: 3, ret: -0.15 }, o = DWZ.run(P, 3000, 7, null, st), a0 = o.ages[0], ir = S.retire - a0, ib = o.stress, base = o;
    const same = Math.max(...[0, 1, 2, 3, 4].map(q => Math.abs(base.W[2][ir - 1] - ib.W[2][ir - 1]))) < 1e-9;
    rec("壓力測試：" + nm, "退休前資產路徑與原本完全相同（只動退休後）", same, `退休前一年資產中位 ${base.W[2][ir - 1].toFixed(4)} vs ${ib.W[2][ir - 1].toFixed(4)}`);
    rec("壓力測試：" + nm, "退休後第 3 年資產中位數低於原本", ib.W[2][ir + 3] < base.W[2][ir + 3], `${base.W[2][ir + 3].toFixed(3)} → ${ib.W[2][ir + 3].toFixed(3)}（U 單位）`);
    rec("壓力測試：" + nm, "見底率與遺產方向正確（見底率不下降、遺產不增加）", ib.exhaustRate >= base.exhaustRate - 1e-9 && ib.bqMedian <= base.bqMedian + 1e-9, `見底 ${pc(base.exhaustRate)} → ${pc(ib.exhaustRate)}｜遺產中位 ${base.bqMedian.toFixed(3)} → ${ib.bqMedian.toFixed(3)}`);
  });
  const nos = DWZ.run(buildP(DEF), 3000, 7, null), nos2 = DWZ.run(buildP(DEF), 3000, 7, null, null);
  rec("壓力測試：核心模型", "不帶壓力參數時結果與原本逐位相同", nos.W[2].every((v, i) => v === nos2.W[2][i]) && !nos2.stress, "stress=null");
  // ---- 7. input guard: normalize() + engine entry (poison values, idempotence, seeded fuzz) ----
  const { SPEC, normalize } = DWZ_PARAMS, poison = ["", " ", "NaN", "abc", null, undefined, NaN, Infinity, -Infinity, -1, 1e9, 1e-9, "0x10", "1e9", "1e400", {}, [], "__proto__", "x".repeat(1000), true];
  const keys = Object.keys(SPEC);
  let badKeys = [], idemBad = 0, poisonN = 0;
  keys.forEach(k => poison.forEach(v => {
    poisonN++;
    try {
      const n = normalize({ [k]: v }), x = n.S[k], sp = SPEC[k];
      const ok = sp.opts ? sp.opts.includes(String(x)) : (Number.isFinite(x) && (sp.min === null || (x >= sp.min && x <= sp.max)));
      if (!ok) badKeys.push(k + "=" + String(v).slice(0, 12));
      const n2 = normalize(n.S); if (n2.notes.length || JSON.stringify(n2.S) !== JSON.stringify(n.S)) idemBad++;
    } catch (e) { badKeys.push(k + " 丟例外：" + String(e).slice(0, 40)); }
  }));
  rec("輸入防呆", `毒值表：${keys.length} 個欄位 × ${poison.length} 種壞值（${poisonN} 組）normalize 後皆為有限且在範圍內／選項內`, badKeys.length === 0, badKeys.slice(0, 5).join("；") || "全部通過");
  rec("輸入防呆", "normalize 冪等（輸出再正規化不再修正、不變）", idemBad === 0, idemBad + " 組不冪等");
  const evil = normalize(JSON.parse('{"__proto__":{"polluted":1},"constructor":"x","foo":1,"incomeWork":"300000"}'));
  rec("輸入防呆", "未知鍵與 __proto__ 被丟棄、不汙染原型；合法鍵照常讀入", !("foo" in evil.S) && !({}).polluted && evil.S.incomeWork === 300000, JSON.stringify({ incomeWork: evil.S.incomeWork, foo: evil.S.foo }));
  rec("輸入防呆", "選單值不在選項內時改回預設（sex=abc）", normalize({ sex: "abc" }).S.sex === DEF.sex && normalize({ sex: "abc" }).notes.length === 1, "sex=" + normalize({ sex: "abc" }).S.sex);
  rec("輸入防呆", "超出範圍會夾住並留下提示（工作期年所得 50,000）", normalize({ incomeWork: "50000" }).S.incomeWork === SPEC.incomeWork.min && normalize({ incomeWork: "50000" }).notes.length === 1, "→ " + normalize({ incomeWork: "50000" }).S.incomeWork);
  // engine entry guard: parameters that bypass normalize must still be refused with a named field
  [["年所得 0", { incomeWork: 0 }, "w0"], ["年所得 NaN", { incomeWork: NaN }, ""], ["年所得為負", { incomeWork: -1 }, ""], ["持有資產為負", { w0: -100000 }, "w0"], ["股票波動為負", { sdE: -1 }, "sdE"], ["相關係數 2", { corr: 2 }, "corr"], ["γ=0", { gamma: 0 }, "gamma"], ["稅率 150%", { taxWork: 150 }, "taxWork"]].forEach(([nm, over, fld]) => {
    let msg = ""; try { DWZ.run(buildP(Object.assign({}, DEF, over)), 100, 7, null); } catch (e) { msg = String(e.message || e); }
    rec("輸入防呆", "引擎入口拒絕：" + nm, msg.startsWith("INVALID_PARAM:") && (!fld || msg === "INVALID_PARAM:" + fld), msg || "沒有丟錯");
  });
  // seeded fuzz: random settings (valid, out-of-range, poison) through normalize -> buildP -> run; outputs must be finite wherever somebody is alive
  { const rng = DWZ.mulberry32(20261207); let fails = [], ran = 0;
    for (let t = 0; t < 400; t++) { // normalize + buildP only
      const raw = {}; keys.forEach(k => { if (rng() < 0.3) { const sp = SPEC[k], r = rng(); raw[k] = r < 0.25 ? poison[Math.floor(rng() * poison.length)] : sp.opts ? sp.opts[Math.floor(rng() * sp.opts.length)] : sp.min + (sp.max - sp.min) * (r < 0.6 ? rng() : (rng() * 3 - 1)); } });
      try { const S = normalize(raw).S; const P = buildP(S); DWZ.validateP(P); } catch (e) { fails.push(String(e.message || e).slice(0, 50) + " @" + JSON.stringify(raw).slice(0, 80)); }
    }
    rec("輸入防呆", "fuzz：400 組隨機／壞值設定經 normalize→buildP→引擎驗證皆不丟錯", fails.length === 0, fails.slice(0, 3).join(" ｜ ") || "全部通過");
    let nanFails = [];
    for (let t = 0; t < 8; t++) {
      const raw = {}; keys.forEach(k => { if (rng() < 0.35) { const sp = SPEC[k]; raw[k] = sp.opts ? sp.opts[Math.floor(rng() * sp.opts.length)] : sp.min + (sp.max - sp.min) * rng(); } });
      const S = normalize(raw).S, o = DWZ.run(buildP(S), 150, 11, null); ran++;
      const bad = o.W[2].some((v, i) => o.alive[i] > 0 && !Number.isFinite(v)) || o.T[2].some((v, i) => o.alive[i] > 0 && !Number.isFinite(v)) || !(o.exhaustRate >= 0 && o.exhaustRate <= 1) || !Number.isFinite(o.bqMedian);
      if (bad) nanFails.push(JSON.stringify(raw).slice(0, 120));
    }
    rec("輸入防呆", `fuzz：${ran} 組合法隨機設定跑完整引擎，輸出皆有限、機率介於 0–1`, nanFails.length === 0, nanFails[0] || "全部通過"); }
  // ---- 8. random-settings anomaly audit: hard invariants over the whole output (seeded; browser audit ran 120 settings, 0 hard anomalies) ----
  { const rng = DWZ.mulberry32(9051), Ur = (a, b) => a + (b - a) * rng(); let probs = [], ran = 0;
    for (let t = 0; t < 10; t++) {
      const raw = t % 2 ? {} : { incomeWork: Math.exp(Ur(Math.log(2e5), Math.log(3e6))), w0: Math.exp(Ur(Math.log(1e4), Math.log(1.5e7))), retire: Math.round(Ur(50, 75)), start: Math.round(Ur(25, 60)), medMult: Ur(0.5, 4), muE: Ur(-2, 10), ltc: rng() < 0.4 ? 1 : 0, b: rng() < 0.4 ? 0 : Ur(0, 40) };
      if (t % 2) keys.forEach(k => { if (rng() < 0.5) { const sp = SPEC[k]; raw[k] = sp.opts ? sp.opts[Math.floor(rng() * sp.opts.length)] : Ur(sp.min, sp.max); } });
      const S = normalize(raw).S, P = buildP(S), o = DWZ.run(P, 300, 5 + t, null); ran++;
      const tol = v => 1e-6 * (1 + Math.abs(v)); let why = "";
      for (let i = 0; i < o.ages.length && !why; i++) {
        if (o.alive[i] < 1) continue;
        for (const arr of [o.W, o.T, o.S]) for (let q = 0; q < 5; q++) if (!Number.isFinite(arr[q][i])) why = "非有限值@" + o.ages[i];
        if (!why && o.alive[i] >= 50) {
          for (const arr of [o.W, o.T]) for (let q = 0; q < 4; q++) if (arr[q][i] > arr[q + 1][i] + tol(arr[q + 1][i])) why = "分位數順序@" + o.ages[i];
          if (!why && o.T[0][i] < P.cmin * (1 - 1e-6)) why = "消費低於安全網@" + o.ages[i];
          if (!why && o.W[0][i] < -1e-9) why = "資產為負@" + o.ages[i];
        }
      }
      if (!why && !(o.exhaustRate >= 0 && o.exhaustRate <= 1)) why = "機率超出 0–1";
      if (!why && !(o.bqMedian >= 0)) why = "遺產為負";
      if (why) probs.push(why + " " + JSON.stringify(raw).slice(0, 80));
    }
    rec("隨機設定異常審計", `${ran} 組隨機設定：數值有限、分位數遞增、消費不低於安全網、資產不為負、機率在 0–1、遺產不為負`, probs.length === 0, probs[0] || "全部通過"); }
  return R;
}
if (typeof module !== "undefined") module.exports = { dwzChecks };
