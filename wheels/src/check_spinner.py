"""Checks for the corner spinner wheels: housing in its slot, wheels on the ground, full swivel clear of the
housing, the base and the screws, and how far a wheel reaches past the base's outline. -> build/checks_spinner.json"""
import json
import build123d as bd
import spinner as S

vol = lambda a, b: (lambda x: round(x.volume, 3) if x and x.solids() else 0.0)(a & b)
E = S.envelope()
B = S.new_base(E=E)
H = {c: S.housing(c, E) for c in S.CORNERS}
out = {"ground_z": S.GROUND, "ground_below_base_mm": S.GROUND_DROP}
for c in S.CORNERS:
    h, sc = H[c], S.screws(c)
    r = {"wheel_bottom_z": round(S.fork(c).bounding_box().min.Z, 2),
         "housing_vs_base_mm3": vol(h, B), "housing_gap_to_base_mm": round(h.distance_to(B), 3),
         "screws_vs_base_mm3": vol(sc, B), "screw_thread_in_housing_mm3": vol(sc, h),
         "housing_vs_other_housings": [vol(h, H[o]) for o in S.CORNERS if o != c]}
    hits, reach = [], 0.0
    for a in range(0, 360, 15):
        f = S.fork(c, a)
        hh = {k: vol(f, p) for k, p in (("housing", h), ("base", B), ("screws", sc)) if vol(f, p) > 1e-3}
        if hh:
            hits.append((a, hh))
        bb = f.bounding_box()
        reach = max(reach, S.X0 - bb.min.X, bb.max.X - S.X1, S.Y0 - bb.min.Y, bb.max.Y - S.Y1)
    r["swivel_0_360"] = hits or "clear of housing, base and screws"
    r["max_reach_past_base_outline_mm"] = round(reach, 2)
    r["other_wheels"] = [vol(S.fork(c), S.fork(o)) for o in S.CORNERS if o != c]
    out[c] = r
json.dump(out, open(S.ROOT / "build" / "checks_spinner.json", "w"), indent=1)
print(json.dumps(out, indent=1))
