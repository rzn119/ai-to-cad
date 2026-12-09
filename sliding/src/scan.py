import json
from pathlib import Path
import build123d as bd
from OCP.STEPControl import STEPControl_Reader
ROOT = Path(__file__).resolve().parent.parent
r = STEPControl_Reader(); r.ReadFile(str(ROOT / "build" / "sliding.stp")); r.TransferRoots()
sh = bd.Shape.cast(r.OneShape())
sol = sh.solids()
print("solids", len(sol), "shells", len(sh.shells()), "faces", len(sh.faces()), "edges(free curves?)", len(sh.edges()))
bd.export_brep(bd.Compound(sol), str(ROOT / "build" / "solids.brep"))
out = []
for k, s in enumerate(sol):
    b = s.bounding_box()
    out.append({"k": k, "min": [round(v, 1) for v in (b.min.X, b.min.Y, b.min.Z)], "max": [round(v, 1) for v in (b.max.X, b.max.Y, b.max.Z)],
                "size": [round(v, 1) for v in (b.size.X, b.size.Y, b.size.Z)], "vol": round(s.volume), "faces": len(s.faces())})
json.dump(out, open(ROOT / "build" / "index.json", "w"))
tot = bd.Compound(sol).bounding_box(); print("overall", tot.min, tot.max)
for e in sorted(out, key=lambda e: -e["vol"])[:45]:
    print(e["k"], e["size"], e["vol"], e["faces"], "at", e["min"])
bd.export_gltf(bd.Compound(sol), str(ROOT / "build" / "all.glb"), binary=True, linear_deflection=0.3, angular_deflection=0.3)
