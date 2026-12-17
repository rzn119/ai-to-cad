"""Checks for the frame-to-shell joint (frame_joint.py). Writes build/checks_joint.json."""
import json
import build123d as bd
import slide_lock as M
import frame_joint as J

S = M.load_model()
P = J.build(S)
out = {}
vol = lambda x: round(x.volume, 2) if x and x.solids() else 0.0
for lid in M.LIDS:
    fr, sh = P["frames"][lid], P["shell"]
    orig = vol(S[J.SHELL] & S[M.FRAME_IDX[lid]])
    new = vol(sh & fr)
    out[f"shell_vs_frame_{lid}"] = {"overlap_original_model_mm3": orig, "overlap_now_mm3": new}
    t, g = J.tongue(S[J.SHELL], lid), J.groove(S[J.SHELL], lid)
    out[f"tongue_{lid}"] = {"tongue_in_groove_min_gap_mm": round(t.distance_to(fr), 3),
                            "groove_to_T_slot_aluminium_mm": round(min(g.distance_to(M.slot(lid, M.SIDES[sd][0])) for sd in M.SIDES), 2)}
    clips = [c for c in P["clips"] if (c.center().Y > -1048) == (lid == "back")]
    res = []
    for c in clips:
        r = {"vs_frame": vol(c & fr), "vs_shell": vol(c & sh), "vs_panel": vol(c & P["panels"][lid]),
             "hook_contact_gap": round(c.distance_to(fr), 3), "barb_contact_gap": round(c.distance_to(sh), 3)}
        res.append(r)
    out[f"clips_{lid}"] = {k: sorted({r[k] for r in res}) for k in res[0]}
    # lid parts and runners over the travel against the clips
    lid_parts = [S[k] for k in range(len(S)) if M.is_lid(S[k], lid) and k not in set(M.old_runner_bits(S))]
    hits = []
    for dz in (0, 100, 200, 300, M.TRAVEL):
        for p in lid_parts + [M.runner(lid, sd) for sd in M.SIDES]:
            q = bd.Pos(0, 0, dz) * p
            for c in clips:
                if vol(q & c) > 1e-3:
                    hits.append(dz)
    out[f"lid_vs_clips_{lid}"] = "clear over the travel" if not hits else sorted(set(hits))
    # lock parts vs clips
    lock = [f(lid, sd) for sd in M.SIDES for f in (M.stop_insert, M.top_plug, M.housing, M.plunger)]
    out[f"lock_parts_vs_clips_{lid}"] = "clear" if not any(vol(a & c) > 1e-3 for a in lock for c in clips) else "HIT"
# runner sweep against the new frames (the joint cuts the frames)
sweep = {}
for lid in M.LIDS:
    for sd in M.SIDES:
        h = [dz for dz in [0] + list(range(15, int(M.TRAVEL), 15)) + [M.TRAVEL] if vol(M.runner(lid, sd, dz) & P["frames"][lid]) > 1e-3]
        sweep[f"{lid}_{sd}"] = h or "clear"
out["runner_sweep_vs_new_frames"] = sweep
json.dump(out, open(M.ROOT / "build" / "checks_joint.json", "w"), indent=1)
print(json.dumps(out, indent=1))
