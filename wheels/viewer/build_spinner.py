"""Embed the spinner GLBs and meta into viewer/spinner.html (run after src/export_spinner.py)."""
import json, base64, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
d = R / "build" / "viewer_spinner"
t = (R / "viewer" / "spinner_template.html").read_text()
glbs = {p.stem: base64.b64encode(p.read_bytes()).decode() for p in sorted(d.glob("*.glb"))}
(R / "viewer" / "spinner.html").write_text(t.replace("__GLBS__", json.dumps(glbs)).replace("__META__", (d / "meta.json").read_text()))
print("ok", sum(len(v) for v in glbs.values()))
