"""Joint between each aluminium body frame (6061-T6 extrusion) and a ready-made polycarbonate suitcase shell,
front and back, with NO change to the shell (no holes, no tongue, no windows) and no change to the panels.

The frame profile gets a bonding skirt: a 1.5 mm wall that reaches SKIRT_L = 15 mm over the OUTSIDE of the shell's
edge (sides, corners and top), 0.5 mm clear of the shell for the adhesive, joined to the frame by a 2 mm lip.
Bond with a flexible structural adhesive for PC to aluminium (MS polymer or PU, with the PC primer its maker
names; not epoxy or cyanoacrylate, which can crack PC), or with acrylic foam tape (VHB type) of the gap's thickness.
The bond area is about 15 mm x 1200 mm of edge per frame.
The skirt goes outside because the back panel sits flush against the shell's inner wall.
"""
import build123d as bd
import slide_lock as M

SHELL = 6
BODY_FACE = {"front": (-1140.43, +1), "back": (-955.76, -1)}     # frame body-side face y, direction into the body
SHELL_END = {"front": -1140.46, "back": -955.76}
GAP, SKIRT_T, SKIRT_L, LIP = 0.5, 1.5, 15.0, 2.0
SHELL_IN = (7168.39, 7480.89)        # the shell's inner faces (x) and its open bottom
SHELL_BOTTOM = -177.24


def _section(shell):
    """The shell wall's U cross-section just inside the front edge, in the plane y = 0 offset."""
    y0, s = SHELL_END["front"], BODY_FACE["front"][1]
    yc = y0 + s * 0.3
    cut = shell & bd.Pos(7100, yc, -300) * bd.Box(500, 0.02, 700, align=(bd.Align.MIN, bd.Align.CENTER, bd.Align.MIN))
    f = max((f for f in cut.faces() if abs(abs(f.normal_at().Y) - 1) < 1e-3), key=lambda f: f.area)
    return bd.Pos(0, -f.center().Y, 0) * f


def _grow(face, d):
    return bd.Face(face.outer_wire().offset_2d(d, kind=bd.Kind.ARC))


INNER_TOP, INNER_R = 280.0 - 4.46, 17.54 - 4.46      # the shell's inner top face and inner corner radius at its edges


def _outside_only(face):
    """Keep what lies outside the shell: drop the hollow inside the U (a rounded rectangle matching the shell's
    inner faces) and everything below its open bottom."""
    z0 = SHELL_BOTTOM - 60
    hollow = bd.Pos(SHELL_IN[0], -1, z0) * bd.Box(SHELL_IN[1] - SHELL_IN[0], 3, INNER_TOP - z0, align=(bd.Align.MIN,) * 3)
    top_edges = hollow.edges().filter_by(bd.Axis.Y).group_by(bd.Axis.Z)[-1]
    hollow = bd.fillet(top_edges, INNER_R)
    below = bd.Pos(7000, -1, SHELL_BOTTOM - 100) * bd.Box(700, 3, 100, align=(bd.Align.MIN,) * 3)
    slab = bd.extrude(face, amount=0.5, dir=(0, 1, 0))
    return slab - hollow - below


def skirt(shell, lid):
    """The bonding skirt with its lip, ready to be added to the frame."""
    sec = _section(shell)
    outer, inner = _grow(sec, GAP + SKIRT_T), _grow(sec, GAP)
    y0, s = BODY_FACE[lid]
    # the skirt: the band between inner and outer, outside the shell only, from the frame's face 15 mm into the body
    band = _outside_only(outer) - _outside_only(inner)
    band_face = max((f for f in band.faces() if abs(f.normal_at().Y + 1) < 1e-3), key=lambda f: f.area)
    sk = bd.extrude(bd.Pos(0, y0 - band_face.center().Y, 0) * band_face, amount=SKIRT_L, dir=(0, s, 0))
    # the lip: everything inside `outer` (outside the hollow) over the frame's last LIP mm, joining the skirt to the frame
    lip_slab = _outside_only(outer)
    lip_face = max((f for f in lip_slab.faces() if abs(f.normal_at().Y + 1) < 1e-3), key=lambda f: f.area)
    lip = bd.extrude(bd.Pos(0, y0 - lip_face.center().Y, 0) * lip_face, amount=LIP, dir=(0, -s, 0))
    return sk + lip


def build(S):
    """Returns the frames with their skirts. The shell and the panels are not changed."""
    frames = {lid: M.new_frame(S[M.FRAME_IDX[lid]], lid) + skirt(S[SHELL], lid) for lid in M.LIDS}
    return {"frames": frames, "replaced": set(M.FRAME_IDX.values()) | {15, 16, 17, 18, 19, 20}}   # + the six tabs


if __name__ == "__main__":
    S = M.load_model()
    P = build(S)
    for lid, f in P["frames"].items():
        b = f.bounding_box()
        print(lid, "valid", f.is_valid, "x", round(b.min.X, 2), round(b.max.X, 2), "y", round(b.min.Y, 2), round(b.max.Y, 2))
