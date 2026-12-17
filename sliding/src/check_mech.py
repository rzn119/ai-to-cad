"""Checks for the pull-pin slide lock: (1) runners over the whole travel vs frame, stop, plug, housing;
(2) the whole lid (incl. the foot hinges) vs every new part; (3) the pin: where it rides and how far it is
pushed out; it must be seated at both ends of travel; (4) end stops; (5) load estimates."""
import json, math
import build123d as bd
import slide_lock as M
import extra_body as E

S = M.load_model()
rm = set(M.old_runner_bits(S))
out = {"replaced_sliding3_parts": len(rm)}
for lid in M.LIDS:
    fr = M.new_frame(M.orig_frame(lid), lid)
    lid_parts = [(k, S[k]) for k in range(len(S)) if k not in rm and M.is_lid(S[k], lid)]
    for side in M.SIDES:
        fixed = [("frame", fr), ("stop", M.stop_insert(lid, side)), ("top_plug", M.top_plug(lid, side)), ("housing", M.housing(lid, side))]
        hits = {}
        for dz in [0, 0.5] + list(range(15, int(M.TRAVEL) - 2, 15)) + [M.TRAVEL - 0.5, M.TRAVEL]:
            r = M.runner(lid, side, dz)
            for nm, f in fixed:
                x = r & f
                if x and x.volume > 1e-3:
                    hits.setdefault(nm, []).append((dz, round(x.volume, 3)))
        out[f"runner_sweep_{lid}_{side}"] = hits or f"clear over 0..{M.TRAVEL:g} mm"
        r0, r1 = M.runner(lid, side, 0), M.runner(lid, side, M.TRAVEL)
        out[f"end_stops_{lid}_{side}"] = {"shelf: slider on stop (gap)": round(r0.distance_to(M.stop_insert(lid, side)), 3),
                                          "suitcase: slider under top plug (gap)": round(r1.distance_to(M.top_plug(lid, side)), 3)}
        # pin seated at both ends: engaged plunger vs runner
        for nm, dz in (("shelf", 0.0), ("suitcase", M.TRAVEL)):
            x = M.plunger(lid, side) & M.runner(lid, side, dz)
            out[f"pin_seated_{nm}_{lid}_{side}"] = "seated, no overlap" if not x or x.volume < 1e-3 else f"overlap {x.volume:.2f}"
        x = M.plunger(lid, side) & fr
        out[f"pin_vs_frame_{lid}_{side}"] = "clear" if not x or x.volume < 1e-3 else round(x.volume, 3)
    # whole lid vs new parts
    news = [("frame", fr)] + [(f"{n}_{sd}", f(lid, sd)) for sd in M.SIDES for n, f in
                              (("stop", M.stop_insert), ("top_plug", M.top_plug), ("housing", M.housing), ("plunger_pulled", lambda l, s_: M.plunger(l, s_, M.PIN_STROKE)))]
    orig_frame = M.orig_frame(lid)
    hits = {}
    for dz in [0, 100, 200, 300, 310, 320, M.TRAVEL]:
        for k, p in lid_parts:
            if p.bounding_box().max.Z + dz < -200:
                continue
            q = bd.Pos(0, 0, dz) * p
            for nm, f in news:
                x = q & f
                if x and x.volume > 1e-3:
                    v = x.volume
                    if min(tuple(x.bounding_box().size)) < 0.05:   # flat face contact (boolean noise), not an overlap
                        continue
                    if nm == "frame":                    # subtract what the original model already had
                        o_ = q & orig_frame
                        v -= o_.volume if o_ else 0
                        if v < 0.5:
                            continue
                    hits.setdefault(f"lid part {k} vs {nm}", []).append((dz, round(v, 2)))
    out[f"lid_sweep_{lid}"] = hits or "clear (beyond what the original model already touches)"

# the pin's ride: tip position (distance from slot centre, outer side) the runner allows, per dz
def tip_allowed(dz):
    zc = M.PIN_Z - dz              # pin height in runner (shelf-mode) coordinates
    r = M.PIN_D / 2
    lo, hi = zc - r, zc + r
    def on(a, b):
        return a < hi and b > lo
    hole = abs(zc - M.PIN_Z) < 0.05 or abs(zc - (M.PIN_Z - M.TRAVEL)) < 0.05
    if hole:
        return M.PIN_TIP_IN
    t = 0.0
    if on(M.SLIDER_Z[0], M.SLIDER_Z[1]):
        # head side; the chamfer lowers it near the head's bottom
        zb = M.SLIDER_Z[0]
        cut = max(0.0, M.CHAMFER - max(0.0, lo - zb)) if lo < zb + M.CHAMFER else 0.0
        t = max(t, M.R_HEAD - cut)
    if on(M.STRIP_Z[0], M.STRIP_Z[1]):
        t = max(t, M.R_NECK)
    return max(t, M.PIN_TIP_IN)
dzs = [i * 0.25 for i in range(int(4 * M.TRAVEL) + 1)]
tips = [tip_allowed(dz) for dz in dzs]
push = [t - M.PIN_TIP_IN for t in tips]
out["pin_ride"] = {"pushed_out_max_mm": round(max(push), 2), "pulled_stroke_mm": M.PIN_STROKE,
                   "seated_at_dz": [dz for dz, p in zip(dzs, push) if p == 0]}
json.dump({"dz": dzs, "pin_push": push}, open(M.ROOT / "build" / "give.json", "w"))
A = math.pi * M.PIN_D ** 2 / 4
out["shelf_load"] = {"pin_area_mm2": round(A, 1), "per_pin_N_at_30MPa_shear": round(30 * A), "four_pins_kg": round(4 * 30 * A / 9.81)}
json.dump(out, open(M.ROOT / "build" / "checks.json", "w"), indent=1)
print(json.dumps(out, indent=1))
