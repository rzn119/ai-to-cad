"""Joint between each aluminium body frame (6061-T6 extrusion) and the polycarbonate shell, front and back.

- Tongue and groove: the shell's edge gets a 1.5 mm tongue (its 4.46 mm wall less 1.35 mm each side); it sits
  in a 1.75 mm groove in the frame's body-side face, 0.3 mm clear each side for a flexible adhesive (MS polymer
  or PU, not epoxy or cyanoacrylate). The groove leaves 1.0 mm of aluminium to the lid's T-slot.
  It locates the frame, seals the edge and carries the body's weight in bearing all along the edge.
- Snap clips (POM), 3 per side member, 12 per suitcase, no metal: each clip's hook catches a small groove along
  the frame's inner edge (part of the extrusion) and its barb snaps into a window in the shell wall, pulling the
  shell edge into the frame. The window is 1 mm longer than the barb, so the PC shell can expand and contract
  against the aluminium (3x the expansion). Replaces the six placeholder tabs.
- The front and back panels get small notches where the clips pass.
"""
import build123d as bd
import slide_lock as M

SHELL, PANELS, TABS = 6, {"front": 21, "back": 22}, (15, 16, 17, 18, 19, 20)
BODY_FACE = {"front": (-1140.43, +1), "back": (-955.76, -1)}     # frame body-side face y, direction into the body
SHELL_END = {"front": -1140.46, "back": -955.76}
TONGUE_IN, TONGUE_L = 1.35, 1.5          # tongue: wall less 1.35 each side, 1.5 long
GROOVE_IN, GROOVE_D = 1.05, 1.75         # groove: 0.3 clear each side, 1.75 deep (0.25 past the tongue)
MEMBER_W = 17.86
CLIP_Z = (-100.0, 30.0, 160.0)
CLIP_W = 8.0
SIDE = {"L": dict(outer=7164.04, o=-1, shell_in=7168.39), "R": dict(outer=7485.47, o=+1, shell_in=7480.89)}
# clip, in (w, d): w across from the frame's inner face toward the shell (w>0 toward the shell), d into the body
HOOK_GROOVE = dict(w=(-0.01, 1.2), e=(0.8, 2.6))   # groove in the frame's inner face: 1.2 deep, e = depth into the frame
WINDOW = dict(d=(11.0, 14.0), dz=CLIP_W / 2 + 1.0)  # window in the shell wall; 1 mm longer than the barb (slip)


def _end_sections(shell, lid):
    """The shell wall's cross-section(s) 0.3 mm inside one edge, as faces in a plane y = const."""
    y0, s = SHELL_END[lid], BODY_FACE[lid][1]
    yc = y0 + s * 0.3
    cut = shell & bd.Pos(7100, yc, -300) * bd.Box(500, 0.02, 700, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
    faces = [f for f in cut.faces() if abs(abs(f.normal_at().Y) - 1) < 1e-3 and f.center().Y > yc - 0.005]
    return [bd.Pos(0, y0 - f.center().Y, 0) * f for f in faces]          # moved onto the end plane


def _shrink(face, inset):
    for kind in (bd.Kind.ARC, bd.Kind.INTERSECTION):
        try:
            w = face.outer_wire().offset_2d(-inset, kind=kind)
            return bd.Face(w)
        except Exception:
            continue
    raise RuntimeError("offset failed")


def _band(shell, lid, inset, length, toward_frame=True):
    """The wall's cross-section shrunk by `inset` all round, extruded `length` out of the shell (into the frame).
    The back edge has the same U profile as the front (checked), and its outline will not offset cleanly, so the
    front's shrunk profile is moved to the back edge."""
    s = BODY_FACE[lid][1]
    fronts = _end_sections(shell, "front")
    if lid == "back":
        backs = _end_sections(shell, "back")
        for a, b in zip(sorted(fronts, key=lambda f: f.center().X), sorted(backs, key=lambda f: f.center().X)):
            ba, bb = a.bounding_box(), b.bounding_box()
            assert max(abs(ba.min.X - bb.min.X), abs(ba.max.X - bb.max.X), abs(ba.min.Z - bb.min.Z), abs(ba.max.Z - bb.max.Z), abs(a.area - b.area)) < 0.2
    dy = SHELL_END[lid] - SHELL_END["front"]
    out = None
    for f in fronts:
        e = bd.extrude(bd.Pos(0, dy, 0) * _shrink(f, inset), amount=length, dir=(0, -s if toward_frame else s, 0))
        out = e if out is None else out + e
    return out


def tongue(shell, lid):
    return _band(shell, lid, TONGUE_IN, TONGUE_L + abs(SHELL_END[lid] - BODY_FACE[lid][0]))


def groove(shell, lid):
    g = _band(shell, lid, GROOVE_IN, GROOVE_D + 0.05)
    return bd.Pos(0, BODY_FACE[lid][1] * 0.05, 0) * g


def _box(x0, x1, y0, y1, z0, z1):
    xa, xb = sorted((x0, x1)); ya, yb = sorted((y0, y1)); za, zb = sorted((z0, z1))
    return bd.Pos(xa, ya, za) * bd.Box(xb - xa, yb - ya, zb - za, align=(bd.Align.MIN,) * 3)


def _xw(side, w):
    """x of a point `w` from the frame member's inner face, toward the shell wall."""
    sd = SIDE[side]
    inner = sd["outer"] - sd["o"] * MEMBER_W
    return inner + sd["o"] * w


def _yd(lid, d):
    y0, s = BODY_FACE[lid]
    return y0 + s * d


def hook_groove(lid, side):
    """Groove along the frame side member's inner face (an extrusion feature) for the clip hooks."""
    w0, w1 = HOOK_GROOVE["w"]; e0, e1 = HOOK_GROOVE["e"]
    return _box(_xw(side, w0), _xw(side, w1), _yd(lid, -e0), _yd(lid, -e1), M.FRAME_Z0 + MEMBER_W, M.FRAME_Z1 - MEMBER_W)


def window(lid, side, z):
    sd = SIDE[side]
    return _box(sd["outer"] - sd["o"] * 1.0, sd["shell_in"] - sd["o"] * 0.5, _yd(lid, WINDOW["d"][0]), _yd(lid, WINDOW["d"][1]),
                z - WINDOW["dz"], z + WINDOW["dz"])


def clip(lid, side, z):
    """POM snap clip: a plate on the frame's body-side face, a leg down the frame's inner face with a hook into
    the hook groove, and a leg along the shell's inner face with a barb into the shell window."""
    sd = SIDE[side]
    o = sd["o"]
    xi = _xw(side, 0.0)                                  # frame inner face
    x_shell_leg0 = sd["shell_in"] - o * 0.2              # 0.2 clear of the shell's inner face
    z0, z1 = z - CLIP_W / 2, z + CLIP_W / 2
    plate = _box(xi - o * 1.5, x_shell_leg0, _yd(lid, 0.0), _yd(lid, 2.5), z0, z1)
    leg_f = _box(xi - o * 1.5, xi, _yd(lid, 0.0), _yd(lid, -3.0), z0, z1)
    hook = _box(xi, _xw(side, 1.0), _yd(lid, -HOOK_GROOVE["e"][0]), _yd(lid, -2.4), z0, z1)
    leg_s = _box(x_shell_leg0, x_shell_leg0 - o * 2.0, _yd(lid, 0.0), _yd(lid, 16.0), z0, z1)
    barb = _box(x_shell_leg0, x_shell_leg0 + o * 2.7, _yd(lid, 11.2), _yd(lid, 14.0), z0, z1)
    return plate + leg_f + hook + leg_s + barb


def panel_notch(lid, side, z):
    sd = SIDE[side]
    xi = _xw(side, 0.0)
    return _box(sd["shell_in"], xi - sd["o"] * 2.0, _yd(lid, -0.1), _yd(lid, 6.5), z - CLIP_W / 2 - 0.5, z + CLIP_W / 2 + 0.5)


def build(S):
    """Returns the changed parts: shell, frames, panels, clips (and which original solids they replace)."""
    shell = S[SHELL]
    frames, panels, clips = {}, {}, []
    for lid in M.LIDS:
        shell = shell + tongue(S[SHELL], lid)
    for lid in M.LIDS:
        fr = M.new_frame(S[M.FRAME_IDX[lid]], lid) - groove(S[SHELL], lid)
        pn = S[PANELS[lid]]
        for side in SIDE:
            fr = fr - hook_groove(lid, side)
            for z in CLIP_Z:
                shell = shell - window(lid, side, z)
                pn = pn - panel_notch(lid, side, z)
                clips.append(clip(lid, side, z))
        frames[lid], panels[lid] = fr, pn
    replaced = {SHELL, *PANELS.values(), *TABS, *M.FRAME_IDX.values()}
    return {"shell": shell, "frames": frames, "panels": panels, "clips": clips, "replaced": replaced}


if __name__ == "__main__":
    S = M.load_model()
    J = build(S)
    print("shell valid", J["shell"].is_valid, "frames", {k: v.is_valid for k, v in J["frames"].items()}, "clips", len(J["clips"]))
