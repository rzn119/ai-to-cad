"""STEPs of the new parts and both modes, GLBs for the viewer."""
import json
import build123d as bd
import wheel_socket as W

STEP = W.ROOT / "exports" / "STEP"; STEP.mkdir(parents=True, exist_ok=True)
GLB = W.ROOT / "build" / "viewer"; GLB.mkdir(parents=True, exist_ok=True)
B = W.new_base()
c = "LF"
for nm, shp in (("suitcase_base_with_sockets", B), ("wheel_unit", W.wheel_unit(c)), ("socket_cap", W.cap(c)),
                ("release_slider", W.slider(c)), ("spring_envelope", W.spring(c))):
    bd.export_step(shp, str(STEP / f"{nm}.step"))
fixed = [W.cap(k) for k in W.CORNERS] + [W.spring(k) for k in W.CORNERS]
locked = [W.slider(k) for k in W.CORNERS]
wheels = [W.wheel_unit(k) for k in W.CORNERS]
bd.export_step(bd.Compound([B] + fixed + locked + wheels), str(STEP / "assembly_suitcase_mode_wheels_on.step"))
bd.export_step(bd.Compound([B] + fixed + locked), str(STEP / "assembly_shelf_mode_wheels_off.step"))
g = lambda shp, n: bd.export_gltf(shp, str(GLB / f"{n}.glb"), binary=True, linear_deflection=0.08, angular_deflection=0.2)
g(B, "base"); g(bd.Compound(fixed), "caps_springs")
meta = {"corners": {}, "travel": W.TRAVEL, "ground": W.ground(), "drop": 60.0}
for k, (x, y, d) in W.CORNERS.items():
    g(W.slider(k), f"slider_{k}")
    g(W.wheel_unit(k), f"wheel_{k}")
    meta["corners"][k] = {"x": x, "y": y, "dir": d}
bb = B.bounding_box()
meta["centre"] = [(bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2, (bb.min.Z + bb.max.Z) / 2]
json.dump(meta, open(GLB / "meta.json", "w"))
print(sorted(p.name for p in GLB.glob("*")))
