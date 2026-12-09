import json
from pathlib import Path
import build123d as bd
ROOT = Path(__file__).resolve().parent.parent
S = bd.import_brep(str(ROOT / "build" / "solids.brep")).solids()
idx = json.load(open(ROOT / "build" / "index.json"))
# everything near the back lid / back frame interface (y 60..100)
for e in sorted(idx, key=lambda e: (e["min"][1], e["min"][0], e["min"][2])):
    if e["min"][1] > 55:
        print(e["k"], e["size"], e["vol"], e["faces"], "min", e["min"], "max", e["max"])
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 3, figsize=(24, 9))
for ax, z in zip(axs, (-120, -150, 100)):
    for k in (81, 85, 27, 63, 5, 41) + tuple(e["k"] for e in idx if e["size"][0] < 10 and e["size"][1] < 10):
        sec = S[k].intersect(bd.Pos(7300, 0, z) * bd.Box(600, 600, 0.01)) if False else None
    for e in idx:
        s = S[e["k"]]
        if not (e["min"][2] <= z <= e["max"][2]): continue
        sl = s & (bd.Pos(7160, -160, z) * bd.Box(80, 270, 0.02, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.CENTER)))
        for f in sl.faces():
            if abs(f.normal_at().Z) > 0.9:
                for w in f.wires():
                    pts = [v for v in w.positions(40)] if hasattr(w, "positions") else []
                    xs = [w.position_at(t / 60).X for t in range(61)]; ys = [w.position_at(t / 60).Y for t in range(61)]
                    ax.plot(xs, ys, lw=0.8)
                ax.text(f.center().X, f.center().Y, str(e["k"]), fontsize=6)
                break
    ax.set_aspect("equal"); ax.set_title(f"z = {z}, left side (x 7160-7240)"); ax.grid(alpha=.3)
plt.savefig(ROOT / "build" / "sections.png", dpi=55)
