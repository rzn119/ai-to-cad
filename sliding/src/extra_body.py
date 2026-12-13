"""The suitcase bottom (a surface body), the four swivel casters, the joining rod and the corner plates,
taken from 3d_printing_combined_manufacture2.stp and moved into the sliding model's position (the two
files' bottoms are the same part, 1507.8 mm apart in x and 327.7 mm in y). Cached in build/extra_body.brep."""
from pathlib import Path
import build123d as bd
from OCP.STEPControl import STEPControl_Reader
ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "build" / "extra_body.brep"
DX, DY = 7164.0 - 8671.8, -120.5 - (-448.2)


def _sig(b):
    return tuple(round(v, 2) for v in (b.min.X, b.min.Y, b.min.Z, b.max.X, b.max.Y, b.max.Z))


def build():
    r = STEPControl_Reader(); r.ReadFile(str(ROOT / "build" / "manufacture2.stp")); r.TransferRoots()
    sh = bd.Shape.cast(r.OneShape())
    sols = sh.solids()
    sol_sig = {_sig(s.bounding_box()) for s in sols}
    picked = []
    # the bottom: the surface body under the shell
    for s in sh.shells():
        b = s.bounding_box()
        if _sig(b) not in sol_sig and len(s.faces()) > 50 and b.max.Z < -170:
            picked.append(("bottom", s))
    for s in sols:
        b = s.bounding_box()
        if not (-455 <= b.min.Y and b.max.Y <= -250):           # the assembled body only
            continue
        dims = sorted((round(b.size.X, 1), round(b.size.Y, 1), round(b.size.Z, 1)))
        if b.max.Z <= -204.9 and dims != [22.2, 30.8, 40.2]:     # casters (wheels, axles, forks, swivels) and the rod
            picked.append(("caster_or_rod", s))
        elif dims == [1.6, 7.6, 10.0]:                           # corner plates
            picked.append(("plate", s))
    moved = [bd.Pos(DX, DY, 0) * s for _, s in picked]
    bd.export_brep(bd.Compound(moved), str(CACHE))
    return [k for k, _ in picked]


def load():
    if not CACHE.exists():
        build()
    c = bd.import_brep(str(CACHE))
    return list(c.solids()) + [s for s in c.shells() if len(s.faces()) > 50]


if __name__ == "__main__":
    from collections import Counter
    print(Counter(build()))
    print(len(load()), "bodies")
