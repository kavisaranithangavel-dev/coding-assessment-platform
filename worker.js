importScripts("https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js");
const ready = loadPyodide().then(py => { postMessage({ready: true}); return py; });
onmessage = async e => {
  const py = await ready;
  py.globals.set("user_code", e.data.code);
  py.globals.set("tests_json", JSON.stringify(e.data.tests));
  try {
    const out = py.runPython(`
import json
def _judge():
    lines = []
    passed = 0
    for i, (args, expected) in enumerate(json.loads(tests_json), 1):
        try:
            space = {}
            exec(user_code, space)
            got = space["solve"](*args)
            ok = json.dumps(got) == json.dumps(expected)
            passed += ok
            lines.append(f"Test {i}: " + ("passed" if ok else f"failed (got {got!r})"))
        except Exception as err:
            lines.append(f"Test {i}: {type(err).__name__}: {err}")
    return json.dumps({"passed": passed, "lines": lines})
_judge()`);
    postMessage(JSON.parse(out));
  } catch (err) { postMessage({passed: 0, lines: [String(err)]}); }
};
