"""Checks for the pull-pin slide lock: (1) runners over the whole travel vs frame, stop, plug, housing;
(2) the whole lid (incl. the foot hinges) vs every new part; (3) the pin: where it rides and how far it is
pushed out; it must be seated at both ends of travel; (4) end stops; (5) load estimates."""
import json, math
import build123d as bd
import slide_lock as M
import extra_body as E

S = M.load_model()
rm = set(M.old_runner_bits(S))
out = {"removed_original_runner_bits": len(rm)}
for lid in M.LIDS:
    fr = M.new_frame(S[M.FRAME_IDX[lid]], lid)
    lid_parts = [(k, S[k]) for k in range(len(S)) if k not in rm and M.is_lid(S[k], lid)]
    for side in M.SIDES:
        fixed = [("frame", fr), ("stop", M.stop_insert(lid, side)), ("top_plug", M.top_plug(lid, side)),
                 ("housing_lower", M.housing(lid, side, "lower")), ("housing_upper", M.housing(lid, side, "upper"))]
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
        for nm, dz, which in (("shelf", 0.0, "lower"), ("suitcase", M.TRAVEL, "upper")):
            r = M.runner(lid, side, dz); pl = M.plunger(lid, side, 0.0, which)
            x = pl & r
            pin = M.x_cyl(lid, M.SIDES[side][0], M.PIN_D, M.SIDES[side][1] * M.PIN_TIP_IN, M.SIDES[side][1] * M.R_HEAD, M.PIN_U, M.PINS[which])
            inside = pin - bd.Pos(0, 0, dz) * (M.xu_box(lid, M.SIDES[side][0], -M.R_HEAD, M.R_HEAD, M.R_HEAD_U0, M.R_HEAD_U1, *M.SLIDER_Z))
            out[f"pin_{which}_in_{nm}_{lid}_{side}"] = {
                "overlap_with_slider": round(x.volume, 3) if x else 0.0,
                "pin_length_outside_slider_head_mm3": round(inside.volume, 3) if inside else 0.0,
                "wall_above_below_mm": [round(M.PIN_U - M.PIN_D / 2 - M.R_HEAD_U0, 2), round(M.R_HEAD_U1 - M.PIN_U - M.PIN_D / 2, 2)]}
        for which in M.PINS:
            for pulled in (0.0, M.PIN_STROKE):
                x = M.plunger(lid, side, pulled, which) & fr
                h = M.plunger(lid, side, pulled, which) & M.housing(lid, side, which)
                bad = [n for n, v in (("frame", x), ("housing", h)) if v and v.volume > 1e-3]
                out.setdefault(f"pins_vs_frame_housing_{lid}_{side}", []).append(f"{which} {'pulled' if pulled else 'in'}: {'clear' if not bad else bad}")
    # whole lid vs new parts
    news = [("frame", fr)] + [(f"{n}_{sd}", f(lid, sd)) for sd in M.SIDES for n, f in
                              (("stop", M.stop_insert), ("top_plug", M.top_plug), ("housing_lower", lambda l, s_: M.housing(l, s_, "lower")),
                               ("housing_upper", lambda l, s_: M.housing(l, s_, "upper")),
                               ("pin_lower_pulled", lambda l, s_: M.plunger(l, s_, M.PIN_STROKE, "lower")),
                               ("pin_upper_pulled", lambda l, s_: M.plunger(l, s_, M.PIN_STROKE, "upper")))]
    orig_frame = S[M.FRAME_IDX[lid]]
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
                    if nm == "frame":                    # subtract what the original model already had
                        o_ = q & orig_frame
                        v -= o_.volume if o_ else 0
                        if v < 0.5:
                            continue
                    hits.setdefault(f"lid part {k} vs {nm}", []).append((dz, round(v, 2)))
    out[f"lid_sweep_{lid}"] = hits or "clear (beyond what the original model already touches)"

# each pin's ride: how far the slider pushes it out, per lid offset dz (0 = shelf, TRAVEL = suitcase)
def push(dz, which):
    zc = M.PINS[which] - dz           # pin height in slider (shelf-mode) coordinates
    r = M.PIN_D / 2
    lo, hi = zc - r, zc + r
    z0, z1 = M.SLIDER_Z
    if abs(zc - M.PIN_Z) < 0.05:
        return 0.0                    # in the hole
    if hi <= z0 or lo >= z1:
        return 0.0                    # slider not there: the pin stands in the empty slot
    # over the head side, less the ramps at its ends
    cut = 0.0
    if lo < z0 + M.CHAMFER:
        cut = max(cut, M.CHAMFER - max(0.0, lo - z0))
    if hi > z1 - M.CHAMFER:
        cut = max(cut, M.CHAMFER - max(0.0, z1 - hi))
    return max(0.0, M.R_HEAD - min(cut, M.CHAMFER) - M.PIN_TIP_IN)
dzs = [i * 0.25 for i in range(int(4 * M.TRAVEL) + 1)]
pl, pu = [push(d, "lower") for d in dzs], [push(d, "upper") for d in dzs]
out["pin_ride"] = {"lower_pushed_out_max_mm": round(max(pl), 2), "upper_pushed_out_max_mm": round(max(pu), 2), "pulled_stroke_mm": M.PIN_STROKE,
                   "lower_seated_at_dz": [d for d, p in zip(dzs, pl) if p == 0 and d < 30][:1] + ["..."],
                   "upper_seated_at_dz": [d for d, p in zip(dzs, pu) if p == 0 and d > M.TRAVEL - 30][-1:]}
json.dump({"dz": dzs, "lower": pl, "upper": pu}, open(M.ROOT / "build" / "give.json", "w"))
A = math.pi * M.PIN_D ** 2 / 4
out["shelf_load"] = {"pin_area_mm2": round(A, 1), "per_pin_N_at_30MPa_shear": round(30 * A), "four_pins_kg": round(4 * 30 * A / 9.81)}
json.dump(out, open(M.ROOT / "build" / "checks.json", "w"), indent=1)
print(json.dumps(out, indent=1))
