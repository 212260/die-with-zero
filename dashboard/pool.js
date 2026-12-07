// Web Worker pool for the engine (for education and research only; not investment advice).
// Workers are built from a Blob holding dwzEngineInit's source, so the page stays a single file that also works from file://
// (if Blob workers are blocked, every job silently runs on the main thread instead: same results, UI just blocks while it computes).
(function (root) {
  "use strict";
  const src = "(" + root.dwzEngineInit.toString() + ")(self);\n" +
    "self.onmessage=function(e){var m=e.data;try{var out=self.DWZ.run(m.P,m.N,m.seed,m.rule,m.stress);self.postMessage({id:m.id,out:out});}catch(err){self.postMessage({id:m.id,error:String(err&&err.stack||err)});}};";
  const n = Math.max(1, Math.min(4, (root.navigator && navigator.hardwareConcurrency || 2) - 1));
  let workers = [], idle = [], queue = [], busy = new Map(), nextId = 1, sync = false, url = null;
  function spawn() {
    try {
      url = URL.createObjectURL(new Blob([src], { type: "text/javascript" }));
      for (let i = 0; i < n; i++) {
        const w = new Worker(url);
        w.onmessage = e => done(w, e.data);
        w.onerror = e => { e.preventDefault && e.preventDefault(); fail(w, e.message || "worker error"); };
        workers.push(w); idle.push(w);
      }
    } catch (err) { sync = true; workers = []; idle = []; }
  }
  function pump() {
    while (idle.length && queue.length) {
      const job = queue.shift(), w = idle.pop();
      busy.set(w, job);
      w.postMessage({ id: job.id, P: job.P, N: job.N, seed: job.seed, rule: job.rule, stress: job.stress });
    }
  }
  function done(w, m) {
    const job = busy.get(w); busy.delete(w); idle.push(w);
    if (job && job.id === m.id) { if (m.error) job.reject(new Error(m.error)); else job.resolve(m.out); }
    pump();
  }
  function fail(w, msg) { // a worker died: replace it, rerun its job on the main thread
    const job = busy.get(w); busy.delete(w); workers = workers.filter(x => x !== w); try { w.terminate(); } catch (e) { }
    if (job) runSync(job);
    try { const nw = new Worker(url); nw.onmessage = e => done(nw, e.data); nw.onerror = e => fail(nw, e.message); workers.push(nw); idle.push(nw); } catch (e) { }
    pump();
  }
  function runSync(job) {
    setTimeout(() => { try { job.resolve(root.DWZ.run(job.P, job.N, job.seed, job.rule, job.stress)); } catch (e) { job.reject(e); } }, 0);
  }
  spawn();
  root.DWZ_POOL = {
    get mode() { return sync ? "main-thread" : "worker"; },
    size: n,
    // job = {P, N, seed, rule}; tag groups jobs so cancel(tag) can drop them. Resolves with the same object DWZ.run returns.
    run(job, tag) {
      return new Promise((resolve, reject) => {
        const j = { id: nextId++, P: job.P, N: job.N, seed: job.seed, rule: job.rule || null, stress: job.stress || null, tag: tag || "", resolve, reject };
        if (sync) return runSync(j);
        queue.push(j); pump();
      });
    },
    // drop queued jobs with this tag (their promises never settle) and ignore results of running ones; running workers are restarted so they free up
    cancel(tag) {
      queue = queue.filter(j => j.tag !== tag);
      for (const [w, j] of Array.from(busy)) if (j.tag === tag) {
        busy.delete(w); workers = workers.filter(x => x !== w); try { w.terminate(); } catch (e) { }
        try { const nw = new Worker(url); nw.onmessage = e => done(nw, e.data); nw.onerror = e => fail(nw, e.message); workers.push(nw); idle.push(nw); } catch (e) { }
      }
      pump();
    }
  };
})(typeof window !== "undefined" ? window : globalThis);
