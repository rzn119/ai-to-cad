"""Checks for the frame-to-shell joint (frame_joint.py): skirt gap to the unchanged shell, skirt vs everything
else, lid parts and runners over the travel, lock parts. Writes build/checks_joint.json."""
import json
import build123d as bd
import slide_lock as M
import frame_joint as J
import extra_body as E

S = M.load_model()
P = J.build(S)
out = {"shell_changed": False, "trimmed_parts": {J.TRIMMED[k]: [round(S[k].volume), round(v.volume)] for k, v in P["trimmed"].items()}}
vol = lambda x: round(x.volume, 2) if x and x.solids() else 0.0
rm = set(M.old_runner_bits(S))
extra = [x for x in E.load() if x.solids()]
for lid in M.LIDS:
    fr = P["frames"][lid]
    sk = J.skirt(lid, S)
    y0, s = J.BODY_FACE[lid]
    body_side = bd.Pos(7100, min(y0 + s * 0.1, y0 + s * 20), -300) * bd.Box(500, 19.9, 700, align=(bd.Align.MIN,) * 3)
    out[f"skirt_{lid}"] = {"adhesive_gap_to_shell_mm": round((sk & body_side).distance_to(S[J.SHELL]), 3),
                           "frame_vs_shell_overlap_now_mm3": vol(fr & S[J.SHELL]),
                           "frame_vs_shell_overlap_in_original_model_mm3": vol(M.orig_frame(lid) & S[J.SHELL])}
    # the skirt against every other body part (panels, casters, base...) and the lock parts
    others = [S[k] for k in range(len(S)) if k not in P["replaced"] | {J.SHELL} | rm and not M.is_lid(S[k], lid)] + extra
    others += list(P["trimmed"].values())
    hits = [vol(sk & o) for o in others if vol(sk & o) > 1e-3]
    out[f"skirt_to_trimmed_parts_gap_{lid}"] = [round(sk.distance_to(t), 2) for t in P["trimmed"].values()]
    out[f"skirt_to_top_latches_gap_{lid}"] = [round(sk.distance_to(S[k]), 2) for k in J.NOTCHED]
    lock = [f(lid, sd) for sd in M.SIDES for f in (M.stop_insert, M.top_plug, M.housing)] + \
           [M.plunger(lid, sd, p) for sd in M.SIDES for p in (0.0, M.PIN_STROKE)]
    out[f"skirt_vs_body_parts_{lid}"] = hits or "clear"
    out[f"skirt_vs_lock_parts_{lid}"] = [vol(sk & l) for l in lock if vol(sk & l) > 1e-3] or "clear"
    out[f"housing_to_skirt_gap_{lid}"] = round(min(sk.distance_to(M.housing(lid, sd)) for sd in M.SIDES), 2)
    lid_parts = [S[k] for k in range(len(S)) if M.is_lid(S[k], lid) and k not in rm]
    h = []
    for dz in (0, 100, 200, 300, M.TRAVEL):
        for p in lid_parts + [M.runner(lid, sd) for sd in M.SIDES]:
            if vol(bd.Pos(0, 0, dz) * p & sk) > 1e-3:
                h.append(dz)
    out[f"lid_vs_skirt_{lid}"] = sorted(set(h)) or "clear over the travel"
    out[f"runner_sweep_vs_new_frame_{lid}"] = {sd: [dz for dz in [0] + list(range(15, int(M.TRAVEL), 15)) + [M.TRAVEL]
                                                    if vol(M.runner(lid, sd, dz) & fr) > 1e-3] or "clear" for sd in M.SIDES}
json.dump(out, open(M.ROOT / "build" / "checks_joint.json", "w"), indent=1)
print(json.dumps(out, indent=1))
