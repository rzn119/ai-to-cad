"""GLBs for the animated viewer, STEPs of the new parts and the two assembled modes."""
import json
import build123d as bd
import slide_lock as M
import extra_body as E
import frame_joint as J

S = M.load_model()
OUT = M.ROOT / "build" / "viewer"; OUT.mkdir(parents=True, exist_ok=True)
STEP = M.ROOT / "exports" / "STEP"; STEP.mkdir(parents=True, exist_ok=True)
rm = set(M.old_runner_bits(S))
lid_parts = {lid: [k for k in range(len(S)) if k not in rm and M.is_lid(S[k], lid)] for lid in M.LIDS}
JP = J.build(S)            # frame-to-shell joint: new shell (tongue, windows), frames (grooves), notched panels, clips
body = [S[k] for k in range(len(S)) if k not in rm and k not in JP["replaced"] and not any(k in v for v in lid_parts.values())]
body += [JP["shell"]] + list(JP["panels"].values())
body += E.load()          # the bottom and the casters, from 3d_printing_combined_manufacture2.stp
glb = lambda shp, name: bd.export_gltf(shp, str(OUT / f"{name}.glb"), binary=True, linear_deflection=0.4, angular_deflection=0.35)
glb(bd.Compound(body), "body")
frames = JP["frames"]
glb(bd.Compound(list(frames.values())), "frames")
glb(bd.Compound(JP["clips"]), "clips")
lid, sd = "back", "L"
bd.export_step(JP["clips"][0], str(STEP / "frame_clip.step"))
fixed, meta = [], {"travel": M.TRAVEL, "plungers": [], "stroke": M.PIN_STROKE}
for lid, (y_face, s) in M.LIDS.items():
    glb(bd.Compound([S[k] for k in lid_parts[lid]]), f"lid_{lid}")
    glb(bd.Compound([M.runner(lid, sd) for sd in M.SIDES]), f"runners_{lid}")
    for sd, (xc, o) in M.SIDES.items():
        fixed += [M.stop_insert(lid, sd), M.top_plug(lid, sd), M.housing(lid, sd)]
        glb(M.plunger(lid, sd), f"plunger_{lid}_{sd}")
        meta["plungers"].append({"name": f"plunger_{lid}_{sd}", "lid": lid, "dir": o,
                                 "pos": [xc + o * M.MEMBER, y_face + s * M.PIN_U, M.PIN_Z]})
glb(bd.Compound(fixed), "fixed_parts")
# STEP: new parts (back lid, left corner; the others are copies or mirror images) and both modes assembled
lid, sd = "back", "L"
for nm, shp in (("runner", M.runner(lid, sd)), ("stop_insert", M.stop_insert(lid, sd)), ("top_plug", M.top_plug(lid, sd)),
                ("pin_housing", M.housing(lid, sd)), ("pin_plunger", M.plunger(lid, sd))):
    bd.export_step(shp, str(STEP / f"{nm}.step"))
for l2, f in frames.items():
    bd.export_step(f, str(STEP / f"body_frame_{l2}_T_slot.step"))
for mode, dz in (("shelf_mode", 0.0), ("suitcase_mode", M.TRAVEL)):
    kids = body + list(frames.values()) + fixed + JP["clips"]
    for l2 in M.LIDS:
        kids += [bd.Pos(0, 0, dz) * S[k] for k in lid_parts[l2]] + [M.runner(l2, s2, dz) for s2 in M.SIDES]
        kids += [M.plunger(l2, s2) for s2 in M.SIDES]
    bd.export_step(bd.Compound(kids), str(STEP / f"assembly_{mode}.step"))
c = bd.Compound(S).bounding_box()
meta["centre"] = [(c.min.X + c.max.X) / 2, (c.min.Y + c.max.Y) / 2, (c.min.Z + c.max.Z) / 2]
meta["body_bottom"] = min(b.bounding_box().min.Z for b in body)
meta["lid_bottom"] = min(S[k].bounding_box().min.Z for k in lid_parts["back"])
meta["give"] = json.load(open(M.ROOT / "build" / "give.json"))
meta["p"] = {k: getattr(M, k) for k in ("NECK", "NECK_U", "HEAD", "HEAD_U", "R_NECK", "R_HEAD", "R_HEAD_U0", "R_HEAD_U1",
             "SLIDER_Z", "STRIP_Z", "STRIP_U", "SLOT_TOP", "STOP_Z", "PIN_Z", "PIN_U", "PIN_D", "PIN_TIP_IN", "PIN_STROKE",
             "MEMBER", "FRAME_Z0", "CHAMFER", "HOUSING", "KNOB_D", "KNOB_T")}
json.dump(meta, open(OUT / "meta.json", "w"))
print({p.name: p.stat().st_size for p in OUT.glob("*.glb")}, meta["body_bottom"], meta["lid_bottom"])
