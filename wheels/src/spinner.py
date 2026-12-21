"""Corner spinner wheels for the suitcase base (suitcase_base.stp, mm, the file's coordinates, z up), in the style of
the twin-wheel swivel casters used with the sliding-lid model, sized from the reference photo:
Ø50 wheels, a corner housing about 124 mm across its diagonal, 4 mounting screws on a 27 / 27 / 32 / 54 mm pattern.

Ground: GROUND_DROP = 50 mm below the base's bottom face, so a wheel's top is level with that face and the swivel
must sit inside the base's envelope: each corner of the base gets a WHEEL SLOT, a recess HOUSING_A x HOUSING_B mm
whose ceiling is at z = SLOT_TOP; the base keeps 4.46 mm inner walls around it. The housing (POM/PP) fills the
slot flush with the base's outer faces (incl. the R17.54 bottom edge), screwed up into the slot's ceiling by
4 x M4 from inside the base. Under it, a wheel well open at the bottom holds the swivel fork and the twin wheels.
Per corner: base slot (part of the base), housing, swivel fork with kingpin (steel/POM), 2 wheels (TPU on PP), axle.
"""
import math
import build123d as bd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOTTOM, TOP, WALL = -220.0, -177.24, 4.46
X0, X1, Y0, Y1 = 6179.93, 6501.36, -2073.7, -1904.74
R_EDGE = 17.54                                     # the base's bottom edges along y (at the x sides)
GROUND_DROP = 50.0
GROUND = BOTTOM - GROUND_DROP

HOUSING_A, HOUSING_B = 92.0, 80.0                  # slot along x and y from the corner (diagonal 121.9)
SLOT_TOP = -198.0                                  # slot ceiling (underside); ceiling plate WALL thick above it
GAP = 0.3                                          # housing to the slot's inner walls
PIVOT = (36.0, 36.0)                               # swivel axis from the corner (s along x, t along y, inward)
WHEEL_D, WHEEL_W, WHEEL_GAP, TRAIL = 50.0, 11.0, 6.0, 10.0
AXLE_Z = GROUND + WHEEL_D / 2                      # -245
PLATE_T = 8.0                                      # housing top plate: SLOT_TOP - 8 .. SLOT_TOP
WELL_R = 38.7                                      # wheel well radius (swivel envelope 37.7 + 1)
BEARING = dict(r=11.0, z=(SLOT_TOP - PLATE_T - 7.0, SLOT_TOP - PLATE_T))   # fixed bearing boss under the plate
DISC_Z = (BOTTOM + 2.0, BEARING["z"][0])           # swivel disc: 2 mm above the wheels' top
SCREWS = [(57.0, 19.0), (70.5, 42.38), (48.71, 58.33), (16.87, 55.13)]   # 27 / 27 / 32 / 54 mm, from the photo
SCREW_CLEAR, SCREW_PILOT, PILOT_DEPTH = 4.5, 3.3, 7.0

CORNERS = {"LF": (X0, Y0, +1, +1), "LB": (X0, Y1, +1, -1), "RF": (X1, Y0, -1, +1), "RB": (X1, Y1, -1, -1)}


def wpt(c, s, t):
    x0, y0, dx, dy = CORNERS[c]
    return x0 + dx * s, y0 + dy * t


def wbox(c, s0, s1, t0, t1, z0, z1):
    (xa, ya), (xb, yb) = wpt(c, s0, t0), wpt(c, s1, t1)
    xa, xb = sorted((xa, xb)); ya, yb = sorted((ya, yb))
    return bd.Pos(xa, ya, z0) * bd.Box(xb - xa, yb - ya, z1 - z0, align=(bd.Align.MIN,) * 3)


def zcyl(c, s, t, r, z0, z1):
    x, y = wpt(c, s, t)
    return bd.Pos(x, y, z0) * bd.Cylinder(r, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def envelope():
    """The base's outer form, filled: box with the bottom edges along y rounded R17.54."""
    e = bd.Pos(X0, Y0, BOTTOM) * bd.Box(X1 - X0, Y1 - Y0, TOP - BOTTOM, align=(bd.Align.MIN,) * 3)
    return bd.fillet(e.edges().filter_by(bd.Axis.Y).group_by(bd.Axis.Z)[0], R_EDGE)


def load_base():
    from OCP.STEPControl import STEPControl_Reader
    r = STEPControl_Reader(); r.ReadFile(str(ROOT / "build" / "suitcase_base.stp")); r.TransferRoots()
    return bd.Shape.cast(r.OneShape()).solids()[0]


def new_base(base=None, E=None):
    b = base if base is not None else load_base()
    E = E if E is not None else envelope()
    A, B = HOUSING_A, HOUSING_B
    for c in CORNERS:
        b = b - wbox(c, -1, A, -1, B, BOTTOM - 1, SLOT_TOP)                   # open the corner below the ceiling
    for c in CORNERS:
        slot = (wbox(c, -1, A, -1, B, SLOT_TOP, SLOT_TOP + WALL) +            # ceiling
                wbox(c, A - WALL, A, -1, B, BOTTOM, SLOT_TOP + 0.01) +         # inner walls
                wbox(c, -1, A, B - WALL, B, BOTTOM, SLOT_TOP + 0.01)) & E
        b = b + slot
        for s, t in SCREWS:
            b = b - zcyl(c, s, t, SCREW_CLEAR / 2, SLOT_TOP - 0.1, SLOT_TOP + WALL + 0.1)
    return b


def housing(c, E=None):
    E = E if E is not None else envelope()
    A, B = HOUSING_A - WALL - GAP, HOUSING_B - WALL - GAP
    h = wbox(c, -1, A, -1, B, BOTTOM - 1, SLOT_TOP) & E
    h -= zcyl(c, *PIVOT, WELL_R, BOTTOM - 1, SLOT_TOP - PLATE_T)               # wheel well, open at the bottom
    h += zcyl(c, *PIVOT, BEARING["r"], BEARING["z"][0], BEARING["z"][1] + 0.01)  # bearing boss
    h -= zcyl(c, *PIVOT, 4.1, BEARING["z"][0] - 1, SLOT_TOP - 1.5)            # kingpin bore
    for s, t in SCREWS:
        h -= zcyl(c, s, t, SCREW_PILOT / 2, SLOT_TOP - PILOT_DEPTH, SLOT_TOP + 0.1)
    return h


def screws(c):
    """M4 x 12 pan-head screws from inside the base, through the slot ceiling into the housing."""
    out = []
    for s, t in SCREWS:
        out.append(zcyl(c, s, t, 2.0, SLOT_TOP - PILOT_DEPTH + 1.0, SLOT_TOP + WALL) +
                   zcyl(c, s, t, 3.6, SLOT_TOP + WALL, SLOT_TOP + WALL + 2.8))
    return bd.Compound(out)


def fork(c, swivel_deg=None):
    """Swivel fork + kingpin + axle + twin wheels. swivel_deg: trail direction (default: toward the base's centre)."""
    x0, y0, dx, dy = CORNERS[c]
    if swivel_deg is None:
        swivel_deg = math.degrees(math.atan2(dy, dx))          # wheels trail toward the base's centre
    hub_w = WHEEL_GAP - 0.6
    u = zcyl_local(BEARING["r"], DISC_Z[0], DISC_Z[1] - 0.2)                            # swivel disc
    u += zcyl_local(4.0, DISC_Z[1] - 0.3, SLOT_TOP - 2.0)                               # kingpin
    u += bd.loft([bd.Pos(0, 0, DISC_Z[0]) * bd.Rectangle(16, hub_w).face(),
                  bd.Pos(TRAIL, 0, AXLE_Z + 5) * bd.Rectangle(11, hub_w).face()])        # fork leg
    u += bd.Pos(TRAIL, 0, AXLE_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(7.0, hub_w)          # hub
    u += bd.Pos(TRAIL, 0, AXLE_Z) * bd.Rot(90, 0, 0) * bd.Cylinder(3.0, WHEEL_GAP + 2 * WHEEL_W - 1)   # axle
    for sgn in (-1, 1):
        w = bd.Rot(90, 0, 0) * bd.Cylinder(WHEEL_D / 2, WHEEL_W)
        w = bd.fillet(w.edges(), 3.0)
        w -= bd.Pos(0, sgn * WHEEL_W / 2, 0) * bd.Rot(90, 0, 0) * bd.Cylinder(15.0, 2.0)          # face recess
        w += bd.Pos(0, sgn * (WHEEL_W / 2 - 1.0), 0) * bd.Rot(90, 0, 0) * bd.Cylinder(14.0, 1.6)  # hub cap (silver)
        u += bd.Pos(TRAIL, sgn * (WHEEL_GAP / 2 + WHEEL_W / 2), AXLE_Z) * w
    x, y = wpt(c, *PIVOT)
    return bd.Pos(x, y, 0) * bd.Rot(0, 0, swivel_deg) * u


def zcyl_local(r, z0, z1):
    return bd.Pos(0, 0, z0) * bd.Cylinder(r, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


if __name__ == "__main__":
    E = envelope()
    b = new_base(E=E)
    print("base valid", b.is_valid, len(b.solids()), round(b.volume))
    for c in CORNERS:
        h, f = housing(c, E), fork(c)
        print(c, "housing", h.is_valid, round(h.volume), "fork min z", round(f.bounding_box().min.Z, 2))
