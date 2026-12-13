"""Parts of the suitcase body in manufacture2.stp (assembled region) that have no counterpart in the sliding
model, after the shift that aligns the two bottoms."""
import json
from pathlib import Path
import build123d as bd
from OCP.STEPControl import STEPControl_Reader
ROOT = Path(__file__).resolve().parent.parent
def read(f):
    r = STEPControl_Reader(); r.ReadFile(str(f)); r.TransferRoots(); return bd.Shape.cast(r.OneShape())
A = read(ROOT.parent / "drawings" / "build" / "combined_v4.stp")
B = read(ROOT / "build" / "sliding.stp")
def bodies(sh):
    sol = sh.solids()
    sb = {tuple(round(v, 2) for v in (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z)) for b in (s.bounding_box() for s in sol)}
    extra = [s for s in sh.shells() if tuple(round(v, 2) for v in (lambda b: (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z))(s.bounding_box())) not in sb]
    return [("solid", s) for s in sol] + [("surface", s) for s in extra]
DX, DY = 7164.0 - 8671.8, -120.5 - (-448.2)
a = [(k, s) for k, s in bodies(A) if -455 <= s.bounding_box().min.Y and s.bounding_box().max.Y <= -250]
b = bodies(B)
bb = [(k, s.bounding_box()) for k, s in b]
missing = []
for kind, s in a:
    x = s.bounding_box()
    t = (x.min.X + DX, x.min.Y + DY, x.min.Z, x.max.X + DX, x.max.Y + DY, x.max.Z)
    hit = [k for k, y in bb if max(abs(p - q) for p, q in zip(t, (y.min.X, y.min.Y, y.min.Z, y.max.X, y.max.Y, y.max.Z))) < 1.0]
    if not hit:
        missing.append({"kind": kind, "size": [round(v, 1) for v in (x.size.X, x.size.Y, x.size.Z)], "at_sliding": [round(v, 1) for v in t[:3]], "faces": len(s.faces())})
print(len(a), "body parts in manufacture2;", len(missing), "without a counterpart in the sliding model")
for m in missing: print(m)
json.dump(missing, open(ROOT / "build" / "missing.json", "w"))
