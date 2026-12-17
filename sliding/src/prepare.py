"""Cache the solids and the surface bodies of sliding2.stp and sliding3.stp (build/solids{2,3}.brep,
build/surfaces{2,3}.brep). sliding2 supplies the original frames; sliding3 is the model the lock is built on."""
from pathlib import Path
import build123d as bd
from OCP.STEPControl import STEPControl_Reader
ROOT = Path(__file__).resolve().parent.parent
sig = lambda b: tuple(round(v, 2) for v in (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z))
for n in (2, 3):
    r = STEPControl_Reader(); r.ReadFile(str(ROOT / "build" / f"sliding{n}.stp")); r.TransferRoots()
    sh = bd.Shape.cast(r.OneShape())
    sol = sh.solids()
    ss = {sig(s.bounding_box()) for s in sol}
    surf = [s for s in sh.shells() if sig(s.bounding_box()) not in ss]
    bd.export_brep(bd.Compound(sol), str(ROOT / "build" / f"solids{n}.brep"))
    bd.export_brep(bd.Compound(surf), str(ROOT / "build" / f"surfaces{n}.brep"))
    print(f"sliding{n}:", len(sol), "solids,", len(surf), "surfaces")
