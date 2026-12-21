"""Checks for the detachable wheels: wheel seated and retained when locked, free to drop when released, swivel
clear of everything, ground height, parts clear of each other. Writes build/checks_wheels.json."""
import json
import build123d as bd
import wheel_socket as W

vol = lambda a, b: (lambda x: round(x.volume, 3) if x and x.solids() else 0.0)(a & b)
B = W.new_base()
out = {"ground_below_base_mm": W.GROUND_DROP}
for c in W.CORNERS:
    u, cp, sl, sp = W.wheel_unit(c), W.cap(c), W.slider(c), W.spring(c)
    slr, spr = W.slider(c, True), W.spring(c, True)
    r = {"wheel_bottom_z": round(u.bounding_box().min.Z, 2), "ground_z": W.ground()}
    r["seated_overlaps"] = {k: vol(u, p) for k, p in (("base", B), ("cap", cp), ("slider", sl), ("spring", sp))}
    r["retained_pull_1mm_vs_slider"] = vol(W.wheel_unit(c, dropped=1.0), sl)
    r["released_drop_overlaps"] = {f"{d}mm": vol(W.wheel_unit(c, dropped=d), B + cp + slr) for d in (0, 1, 3, 6, 10, 20)}
    r["insertion_cam"] = "stem tip meets the slot's chamfer" if vol(W.wheel_unit(c, dropped=4.0), sl) > 0 else "no contact"
    r["parts_vs_each_other"] = {"slider_locked_vs_base": vol(sl, B), "slider_locked_vs_cap": vol(sl, cp),
                                "slider_released_vs_base": vol(slr, B), "slider_released_vs_cap": vol(slr, cp),
                                "spring_vs_base": vol(sp, B), "spring_vs_slider": vol(sp, sl), "cap_vs_base": vol(cp, B)}
    sw = []
    for a in range(0, 360, 20):
        ua = W.wheel_unit(c, swivel_deg=a)
        hits = {k: vol(ua, p) for k, p in (("base", B), ("slider", sl), ("cap", cp)) if vol(ua, p) > 1e-3}
        others = [vol(ua, W.wheel_unit(o)) for o in W.CORNERS if o != c]
        if hits or any(others):
            sw.append((a, hits, others))
        bb = ua.bounding_box()
        if bb.min.X < W.X0 or bb.max.X > W.X1 or bb.min.Y < W.Y0 or bb.max.Y > W.Y1:
            sw.append((a, "outside footprint"))
    r["swivel_0_360"] = sw or "clear, inside the footprint"
    out[c] = r
json.dump(out, open(W.ROOT / "build" / "checks_wheels.json", "w"), indent=1)
print(json.dumps(out, indent=1))
