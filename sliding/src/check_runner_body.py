"""Runners over the whole travel against every other part: the body (shell, panels, frames with their bottom bars,
bottom, casters) and their own lid. The runner's key in its lid rail (u < 0) is intended: the rail gets a matching
groove; it is reported separately. Writes build/checks_runner_body.json."""
import json
import build123d as bd
import slide_lock as M
import frame_joint as J
import extra_body as E

S = M.load_model()
P = J.build(S)
rm = set(P["replaced"])
body = [(str(k), S[k]) for k in range(len(S)) if k not in rm and not any(M.is_lid(S[k], l) for l in M.LIDS)]
body += [(f"{l}_{n}", s) for l, m in P["members"].items() for n, s in m.items()]
body += [(f"trimmed_{k}", s) for k, s in P["trimmed"].items()] + [(f"extra{i}", x) for i, x in enumerate(E.load()) if x.solids()]
out = {}
for lid in M.LIDS:
    lidp = [(k, S[k]) for k in range(len(S)) if k not in rm and M.is_lid(S[k], lid)]
    hits, key = {}, {}
    for sd in M.SIDES:
        for dz in [0] + list(range(20, int(M.TRAVEL), 20)) + [M.TRAVEL]:
            r = M.runner(lid, sd, dz)
            for nm, b in body:
                x = r & b
                if x and x.volume > 1e-2 and min(tuple(x.bounding_box().size)) > 0.05:
                    hits.setdefault(f"{sd} vs {nm}", []).append((dz, round(x.volume, 1)))
            for k, p in lidp:
                x = r & (bd.Pos(0, 0, dz) * p)
                if x and x.volume > 1e-2:
                    key[f"{sd} key in lid part {k}"] = round(x.volume)
    out[f"runner_vs_body_{lid}"] = hits or "clear over the travel"
    out[f"runner_key_in_lid_rail_{lid}"] = key
json.dump(out, open(M.ROOT / "build" / "checks_runner_body.json", "w"), indent=1)
print(json.dumps(out, indent=1))
