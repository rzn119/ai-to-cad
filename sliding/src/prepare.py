"""Cache the solids and the surface bodies of sliding2.stp (build/solids2.brep, build/surfaces2.brep)."""
from pathlib import Path
import build123d as bd
from OCP.STEPControl import STEPControl_Reader
ROOT = Path(__file__).resolve().parent.parent
r = STEPControl_Reader(); r.ReadFile(str(ROOT / "build" / "sliding2.stp")); r.TransferRoots()
sh = bd.Shape.cast(r.OneShape())
sol = sh.solids()
sig = lambda b: tuple(round(v, 2) for v in (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z))
ss = {sig(s.bounding_box()) for s in sol}
surf = [s for s in sh.shells() if sig(s.bounding_box()) not in ss]
bd.export_brep(bd.Compound(sol), str(ROOT / "build" / "solids2.brep"))
bd.export_brep(bd.Compound(surf), str(ROOT / "build" / "surfaces2.brep"))
print(len(sol), "solids,", len(surf), "surfaces")
