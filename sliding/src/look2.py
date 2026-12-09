import json
from pathlib import Path
import build123d as bd
ROOT = Path(__file__).resolve().parent.parent
S = bd.import_brep(str(ROOT / "build" / "solids.brep")).solids()
idx = json.load(open(ROOT / "build" / "index.json"))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, axs = plt.subplots(1, 3, figsize=(24, 8))
for ax, z in zip(axs, (100, -120, -300)):
    cut = bd.Pos(7160, 40, z) * bd.Box(40, 70, 0.02, align=(bd.Align.MIN, bd.Align.MIN, bd.Align.CENTER))
    for e in idx:
        if not (e["min"][2] <= z <= e["max"][2] and e["max"][1] > 40 and e["min"][0] < 7200): continue
        sl = S[e["k"]] & cut
        if sl is None or not sl.faces(): continue
        f = max(sl.faces(), key=lambda f: abs(f.normal_at().Z) * f.area)
        for w in f.wires():
            xs = [w.position_at(t / 80).X for t in range(81)]; ys = [w.position_at(t / 80).Y for t in range(81)]
            ax.fill(xs, ys, alpha=0.35); ax.plot(xs, ys, lw=0.8)
        ax.text(f.center().X, f.center().Y, str(e["k"]), fontsize=9)
    ax.set_aspect("equal"); ax.set_title(f"section z = {z} (back, left side)"); ax.grid(alpha=.3)
plt.savefig(ROOT / "build" / "sections.png", dpi=60)
for k in (81, 85, 116, 90, 74, 72, 73, 78):
    e = idx[k]; print(k, e["size"], e["faces"], e["min"], e["max"])
