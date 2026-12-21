"""Joint between each aluminium body frame (6061-T6) and a ready-made polycarbonate suitcase shell, front and back,
with NO change to the shell (no holes, no tongue, no windows), built on sliding3.stp.

The frame gets a HIDDEN bonding skirt: a 1.5 mm wall standing SKIRT_L = 15 mm out of the frame's body-side face,
INSIDE the shell, 0.5 mm clear of the shell's inner wall for the adhesive, along both sides, the rounded corners
and the top (the shell's U; its bottom is open). From outside only the shell and the frame show.
Bond with a flexible structural adhesive for PC to aluminium (MS polymer or PU, with the PC primer its maker
names; not epoxy or cyanoacrylate, which can crack PC), or with acrylic foam tape (VHB type) of the gap's thickness.

Each frame is three members, split at z = SLOT_TOP (224.3) as in sliding3's front frame: a top member across the
full width and two side members. Assembly: slide each runner (with its lid) into its side member's T-slot from the
top, then fit the top member (its top plug closes the slot). The side walls of the slot (2.3 mm) leave no room for
screws at the butt joint: each member is held by its own skirt bond to the shell, and the butt faces are bonded.

Room for the skirt inside the shell (the shell itself is not touched):
  - the front U spacer (a 4 mm U strip of the frame's outline just inside the shell's front edge), the back panel
    and the bar under the top front (sliding3 parts 27, 37, 38) sat against (or through) the shell's inner wall;
    their edges are trimmed to 0.2 mm inside the skirt, i.e. 2.2 mm inside the shell's inner wall. They can be bonded to the skirt's inner face.
  - the two top latches (parts 29, 30) are left as they are; the skirt has a notch around each (0.3 clear).
"""
import build123d as bd
import slide_lock as M

SHELL = 28                            # sliding3.stp index of the shell
BODY_FACE = {"front": (-1140.43, +1), "back": (-955.76, -1)}     # frame body-side face y, direction into the body
GAP, SKIRT_T, SKIRT_L, CLEAR, NOTCH = 0.5, 1.5, 15.0, 0.2, 0.3
SHELL_IN = (7168.39, 7480.89)        # the shell's inner side faces (x); constant along y
INNER_TOP, INNER_R = 275.54, 13.08   # its inner top face and inner corner radius
SHELL_BOTTOM = -177.24               # its open bottom
TRIMMED = {27: "front U spacer", 37: "back panel", 38: "bar under the top front"}
NOTCHED = {29: "top latch", 30: "top latch"}


def inner(d, ya, yb, z0=SHELL_BOTTOM - 60):
    """The shell's inner outline inset by d (rounded top corners), as a prism from ya to yb."""
    x0, x1 = SHELL_IN[0] + d, SHELL_IN[1] - d
    p = bd.Pos(x0, ya, z0) * bd.Box(x1 - x0, yb - ya, INNER_TOP - d - z0, align=(bd.Align.MIN,) * 3)
    return bd.fillet(p.edges().filter_by(bd.Axis.Y).group_by(bd.Axis.Z)[-1], INNER_R - d)


def skirt(lid, S=None):
    y0, s = BODY_FACE[lid]
    ya, yb = sorted((y0 - s * 0.5, y0 + s * SKIRT_L))      # starts 0.5 inside the frame, to fuse with it
    band = inner(GAP, ya, yb, SHELL_BOTTOM) - inner(GAP + SKIRT_T, ya - 1, yb + 1, SHELL_BOTTOM - 1)
    if S is not None:
        for k in NOTCHED:
            b = S[k].bounding_box()
            if b.min.Y < yb and b.max.Y > ya:
                band -= bd.Pos(b.min.X - NOTCH, b.min.Y - NOTCH, b.min.Z - NOTCH) * \
                    bd.Box(b.size.X + 2 * NOTCH, b.size.Y + 2 * NOTCH, b.size.Z + 2 * NOTCH + 5, align=(bd.Align.MIN,) * 3)
    return band


def trimmed(S):
    """The panels and the bar, trimmed to CLEAR inside the skirt."""
    keep = inner(GAP + SKIRT_T + CLEAR, -1300, -800, SHELL_BOTTOM - 100)
    return {k: S[k] & keep for k in TRIMMED}


SPLIT_Z = M.SLOT_TOP                  # members meet here: the T-slot ends, the top plug starts


def members(frame):
    """Split a frame into its top member (full width, z >= SPLIT_Z) and two side members.
    With the top member off, a runner slides into its side member's slot from the top."""
    top = frame & bd.Pos(7000, -1300, SPLIT_Z) * bd.Box(700, 500, 200, align=(bd.Align.MIN,) * 3)
    low = frame & bd.Pos(7000, -1300, SPLIT_Z - 1000) * bd.Box(700, 500, 1000, align=(bd.Align.MIN,) * 3)
    sides = sorted(low.solids(), key=lambda s: s.bounding_box().min.X)
    assert len(top.solids()) == 1 and len(sides) == 2, (len(top.solids()), len(sides))
    return {"top": top.solids()[0], "side_L": sides[0], "side_R": sides[1]}


def build(S):
    """The new frames (each a compound of 3 members) with their skirts, the trimmed panels and the sliding3 parts
    they replace."""
    mem = {lid: members(M.new_frame(M.orig_frame(lid), lid) + skirt(lid, S)) for lid in M.LIDS}
    for lid, k in M.BOTTOM_IDX3.items():
        mem[lid]["bottom"] = M.bottom_bar(S[k], lid)
    frames = {lid: bd.Compound(list(m.values())) for lid, m in mem.items()}
    tr = trimmed(S)
    return {"frames": frames, "members": mem, "trimmed": tr, "replaced": set(M.REPLACED3) | set(tr) | set(M.BOTTOM_IDX3.values())}


if __name__ == "__main__":
    S = M.load_model()
    P = build(S)
    for lid, f in P["frames"].items():
        b = f.bounding_box()
        print(lid, "valid", f.is_valid, len(f.solids()), "x", round(b.min.X, 2), round(b.max.X, 2), "y", round(b.min.Y, 2), round(b.max.Y, 2))
    for lid, m in P["members"].items():
        for n, s in m.items():
            b = s.bounding_box()
            print(" ", lid, n, round(s.volume), [round(v, 2) for v in (b.min.X, b.min.Z, b.max.X, b.max.Z)])
    for k, t in P["trimmed"].items():
        print(k, TRIMMED[k], round(S[k].volume), "->", round(t.volume))
