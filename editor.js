const btn = document.getElementById("run"), out = document.getElementById("out"), box = document.getElementById("code");
let worker, timer, code;
function idle() { btn.disabled = false; btn.textContent = "Submit code"; }
function start() {
  btn.disabled = true; btn.textContent = "Loading Python…";
  worker = new Worker("/static/worker.js");
  worker.onmessage = async e => {
    if (e.data.ready) return idle();
    clearTimeout(timer);
    out.textContent = e.data.lines.join("\n");
    try {
      const res = await fetch("/submit/" + SLUG, {method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({code, passed: e.data.passed})});
      if (!res.ok || res.redirected) throw new Error();
      out.textContent += `\n\nSubmitted: ${e.data.passed} of ${TESTS.length} passed.`;
    } catch { out.textContent += "\n\nNot saved. Log in again and resubmit."; }
    idle();
  };
}
btn.onclick = () => {
  code = box.value; btn.disabled = true; out.textContent = "Running…";
  worker.postMessage({code, tests: TESTS});
  timer = setTimeout(() => { worker.terminate(); out.textContent = "Stopped after 5 seconds. Check for an endless loop."; start(); }, 5000);
};
box.onkeydown = e => {
  if (e.key === "Tab" && !e.shiftKey) { e.preventDefault(); box.setRangeText("    ", box.selectionStart, box.selectionEnd, "end"); }
};
start();
