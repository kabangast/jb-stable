//#region Screen state
// kind: run, ok, fail or retry.
function ui_state(kind, title, label, text) {
  try {
    document.getElementById('title').textContent = title;
    document.getElementById('label').textContent = label;
    document.getElementById('text').textContent = text;
    document.documentElement.dataset.state = kind;
  } catch (ignore_ui) {}
}
const UI_OFF = 'Turn the PS5 fully off, wait 1 minute, turn it on and try again.';
//#endregion

//#region Runs
// Remembers past runs on this console, stops a second run while the jailbreak is on, and
// reloads after a browser-stage miss. Nothing here runs during the kernel stage.
const RUNLOG_KEY = 'elnino_runs';
// Browser-stage misses only. All of them stop before HANDOFF_READY, so no system call was made yet.
const RUNLOG_AGAIN = /^(no-client|no-observer-client|no-client-bucket|no-leak|no-OOB|no-observer-weakptr|invalid-(observer|callable-wrapper|active-fa5|cf|client-table))$/;
const RUNLOG_AGAIN_MAX = 2;
const runlog = {
  t0: Date.now(), again: 0, kernel: false, runs: [], done: false,

  note(tag, data) {
    if (tag === 'HANDOFF_READY') this.kernel = true;
  },

  save() {
    const s = JSON.stringify(this.runs.slice(-30));
    try { localStorage.setItem(RUNLOG_KEY, s); return localStorage.getItem(RUNLOG_KEY) === s; } catch (ignore_save) { return false; }
  },

  start(version) {
    try { const r = JSON.parse(localStorage.getItem(RUNLOG_KEY) || '[]'); if (Array.isArray(r)) this.runs = r; } catch (ignore_read) {}
    const prev = this.runs[this.runs.length - 1];
    if (prev && prev.re && this.t0 >= prev.t && this.t0 - prev.t < 90000) this.again = prev.re;
    if (this.again) pclog(`RELOAD ${this.again}`);
    this.runs.push({ t: this.t0, v: version, ok: -1, k: this.again });
    this.save();
  },

  finish(ok, value) {
    if (this.done) return;
    this.done = true;
    const code = String(value).split('|')[0].slice(0, 40);
    const s = Math.round((Date.now() - this.t0) / 1000);
    if (ok) ui_state('ok', 'Jailbreak successful', `Finished in ${s} seconds`, 'Payload Manager is opening. Wait until all payloads have loaded.');
    else ui_state('fail', 'Jailbreak failed', `Reason: ${code}`, UI_OFF);
    const r = this.runs[this.runs.length - 1];
    if (r) { r.ok = ok ? 1 : 0; r.s = s; r.why = code; this.save(); }
  },

  // True when Payload Manager answers on this console.
  async up() {
    const stop = new AbortController(), timer = setTimeout(() => stop.abort(), 1500);
    try {
      await fetch('http://127.0.0.1:8084/favicon.ico', { mode: 'no-cors', cache: 'no-store', signal: stop.signal });
      return true;
    } catch (ignore_off) { return false; } finally { clearTimeout(timer); }
  },

  // Runs the bar to 90% and returns when it has stopped, so nothing is animating during the exploit.
  async run_bar() {
    await new Promise((r) => setTimeout(r, 100));
    document.documentElement.dataset.bar = '1';
    await new Promise((r) => setTimeout(r, 2300));
  },

  // Nothing must run twice.
  async already_on() {
    if (!(await this.up())) return false;
    this.done = true;
    this.runs.pop();
    this.save();
    pclog('ALREADY ON');
    ui_state('ok', 'Already jailbroken', 'Nothing was run again', 'You can close this app.');
    return true;
  },

  can_retry(value) {
    return !this.kernel && this.runs.length > 0 && this.again < RUNLOG_AGAIN_MAX && RUNLOG_AGAIN.test(String(value));
  },

  // True when the page will reload itself. Needs working storage, so that it can never loop.
  retry(value) {
    const r = this.runs[this.runs.length - 1], v = String(value);
    if (!this.can_retry(v)) return false;
    r.re = this.again + 1;
    if (!this.save()) { r.re = 0; return false; }
    pclog(`WILL RELOAD ${r.re} after ${v}`);
    ui_state('retry', 'Trying again', `Try ${r.re + 1} of ${RUNLOG_AGAIN_MAX + 1}`, "Don't press anything and don't turn the PS5 off.");
    setTimeout(() => { window.location.reload(); }, 3000);
    return true;
  },
};
//#endregion

