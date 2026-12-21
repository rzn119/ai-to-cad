"""STEPs and viewer GLBs for the corner spinner wheels (exports/STEP/spinner/, build/viewer_spinner/)."""
import json
import build123d as bd
import spinner as S

STEP = S.ROOT / "exports" / "STEP" / "spinner"; STEP.mkdir(parents=True, exist_ok=True)
GLB = S.ROOT / "build" / "viewer_spinner"; GLB.mkdir(parents=True, exist_ok=True)
E = S.envelope()
B = S.new_base(E=E)
H = {c: S.housing(c, E) for c in S.CORNERS}
F = {c: S.fork(c) for c in S.CORNERS}
SC = {c: S.screws(c) for c in S.CORNERS}
for nm, shp in (("suitcase_base_with_wheel_slots", B), ("spinner_housing_LF", H["LF"]), ("spinner_fork_wheels_LF", F["LF"]),
                ("screws_M4x12_LF", SC["LF"])):
    bd.export_step(shp, str(STEP / f"{nm}.step"))
bd.export_step(bd.Compound([B] + list(H.values()) + list(F.values()) + list(SC.values())), str(STEP / "assembly_spinner_wheels.step"))
g = lambda shp, n: bd.export_gltf(shp, str(GLB / f"{n}.glb"), binary=True, linear_deflection=0.08, angular_deflection=0.2)
g(B, "base"); g(bd.Compound(list(H.values())), "housings"); g(bd.Compound(list(SC.values())), "screws")
meta = {"corners": {}, "ground": S.GROUND}
for c in S.CORNERS:
    g(S.fork(c, 0.0), f"fork_{c}")
    x, y = S.wpt(c, *S.PIVOT)
    x0, y0, dx, dy = S.CORNERS[c]
    import math
    meta["corners"][c] = {"x": x, "y": y, "rest": math.atan2(dy, dx)}
bb = B.bounding_box()
meta["centre"] = [(bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2]
meta["slot"] = {"a": S.HOUSING_A, "b": S.HOUSING_B, "wall": S.WALL, "gap": S.GAP, "pivot": S.PIVOT, "well": S.WELL_R,
                "screws": S.SCREWS}
json.dump(meta, open(GLB / "meta.json", "w"))
print(sorted(p.name for p in GLB.glob("*")))
