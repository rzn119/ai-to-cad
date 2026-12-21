"""Detachable swivel wheels for the suitcase base (suitcase_base.stp, mm, the file's coordinates, z up).

Suitcase mode: four wheels; ground GROUND_DROP = 50 mm below the base's bottom face.
Shelf mode (lids slid down as legs): the wheels come off - slide the button, the wheel drops out - like the
one-touch quick-release wheels in the reference photo.

Per corner:
  wheel unit (detachable): POM/TPU twin wheels (2 x 36 dia) on a swivel arm with 10 mm trail, a collar that bears on
      the base and an 8 mm steel stem with a groove. The whole unit swivels on its stem in the socket.
  socket (in the base): a boss moulded on the base floor with an 8.3 mm bore through the floor;
  socket cap (POM): closes the boss, holds the slider in its channel; 2 pegs into the boss, bonded;
  slider (POM): a keyhole plate. A spring pushes it so its narrow slot (6.3 wide) sits in the stem's groove (6 dia):
      locked. Its tab comes down through a slot in the floor: the release button, 3 mm proud of the base bottom.
      Slide the button 3.5 mm toward the wheel: the 8.6 mm hole lines up with the stem and the wheel drops out.
      Push a wheel in: the stem's cone cams the slider aside (chamfered slot edge) and it clicks home.
  spring: steel compression spring 4 dia, 9 free, 0.4 wire x 5 coils; 7 long locked, 3.5 released; between the boss
      and the tab, on a seat peg on the tab.
Local coordinates per corner: s along x toward the base's centre (the button side), t along y, w up from the
base's bottom face (z = BOTTOM).
"""
import math
import build123d as bd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOTTOM, FLOOR_T, TOP = -220.0, 4.46, -177.24       # base bottom face, floor thickness, open top
X0, X1, Y0, Y1 = 6179.93, 6501.36, -2073.7, -1904.74
GROUND_DROP = 50.0                                   # ground below the base's bottom face
INSET = 36.0                                         # stem axis from the base's outer edges
CORNERS = {f"{a}{b}": ((X0 + INSET) if a == "L" else (X1 - INSET), (Y0 + INSET) if b == "F" else (Y1 - INSET),
                       +1 if a == "L" else -1) for a in "LR" for b in "FB"}   # name: (x, y, s direction)

# socket
BOSS_R, BOSS_TOP = 11.0, 14.25                       # boss from the floor's top (w 4.46) to w 14.25
BORE_D, STEM_D, STEM_TOP = 8.3, 8.0, 19.5
CAP_TOP = 20.5
PLATE_T, PLATE_W, PLATE_Z0 = 2.0, 10.0, 14.25        # slider plate: w 14.25 .. 16.25
CHANNEL_W, CHANNEL_H = 10.4, 2.2
GROOVE = (13.75, 16.75, 6.0)                         # stem groove w range and its diameter
SLOT_W, BIG_D, TRAVEL = 6.3, 8.6, 3.5                # keyhole: slot width, release hole, button travel
PLATE_S = (-9.0, 22.0)                               # plate s range when locked
TAB_S, TAB_PROUD = (18.0, 22.0), 3.0                 # tab (button), locked
SPRING_D, SPRING_W = 4.0, 9.0                        # spring dia and height (w)

# wheel unit
WHEEL_D, WHEEL_W, WHEEL_GAP, TRAIL = 36.0, 9.0, 6.0, 10.0
COLLAR_D, COLLAR_T = 22.0, 3.0
AXLE_W = -GROUND_DROP + WHEEL_D / 2                  # -32


def _loc(corner, shape):
    """Place a shape built in corner coordinates (s, t, w) into the model."""
    x, y, d = CORNERS[corner]
    return bd.Pos(x, y, BOTTOM) * bd.Rot(0, 0, 0 if d > 0 else 180) * shape


def box(s0, s1, t0, t1, w0, w1):
    return bd.Pos(s0, t0, w0) * bd.Box(s1 - s0, t1 - t0, w1 - w0, align=(bd.Align.MIN,) * 3)


def zcyl(r, w0, w1, s=0.0, t=0.0):
    return bd.Pos(s, t, w0) * bd.Cylinder(r, w1 - w0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def scyl(r, s0, s1, t=0.0, w=0.0):
    return bd.Pos((s0 + s1) / 2, t, w) * bd.Rot(0, 90, 0) * bd.Cylinder(r, s1 - s0)


# ---------- base ----------
def socket_add(corner):
    return _loc(corner, zcyl(BOSS_R, FLOOR_T - 0.5, BOSS_TOP))


def socket_cut(corner):
    c = zcyl(BORE_D / 2, -1, BOSS_TOP + 0.01)                                              # stem bore
    c += bd.Pos(0, 0, -0.01) * bd.Cone(BORE_D / 2 + 0.8, BORE_D / 2, 0.8, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))  # lead-in
    c += box(TAB_S[0] - TRAVEL - 0.5, TAB_S[1] + 0.5, -PLATE_W / 2 - 0.3, PLATE_W / 2 + 0.3, -1, FLOOR_T + 0.5)   # button slot
    for t in (-7.5, 7.5):
        c += zcyl(1.05, BOSS_TOP - 3, BOSS_TOP + 0.01, 0, t)                               # cap pegs
    return _loc(corner, c)


def load_base():
    from OCP.STEPControl import STEPControl_Reader
    r = STEPControl_Reader(); r.ReadFile(str(ROOT / "build" / "suitcase_base.stp")); r.TransferRoots()
    return bd.Shape.cast(r.OneShape()).solids()[0]


def new_base(base=None):
    b = base if base is not None else load_base()
    for c in CORNERS:
        b = b + socket_add(c)
    for c in CORNERS:
        b = b - socket_cut(c)
    return b


# ---------- socket parts ----------
def cap(corner):
    p = zcyl(BOSS_R, BOSS_TOP, CAP_TOP)
    p -= box(-BOSS_R - 1, BOSS_R + 1, -CHANNEL_W / 2, CHANNEL_W / 2, BOSS_TOP - 0.01, BOSS_TOP + CHANNEL_H)   # slider channel
    p -= zcyl(BORE_D / 2, BOSS_TOP - 0.01, STEM_TOP + 0.5)                                 # blind bore for the stem's top
    for t in (-7.5, 7.5):
        p += zcyl(1.0, BOSS_TOP - 2.8, BOSS_TOP + 0.01, 0, t)                              # pegs
    return _loc(corner, p)


def slider(corner, released=False):
    ds = -TRAVEL if released else 0.0
    w0, w1 = PLATE_Z0, PLATE_Z0 + PLATE_T
    p = box(PLATE_S[0], PLATE_S[1], -PLATE_W / 2, PLATE_W / 2, w0, w1)
    hole = zcyl(SLOT_W / 2, w0 - 1, w1 + 1) + box(0, TRAVEL, -SLOT_W / 2, SLOT_W / 2, w0 - 1, w1 + 1) + \
        zcyl(BIG_D / 2, w0 - 1, w1 + 1, TRAVEL)
    p -= hole
    # lead-in: chamfer the slot's lower edge so a stem pushed in cams the slider toward release
    p -= bd.Pos(0, 0, w0 - 0.01) * bd.Cone(SLOT_W / 2 + 1.0, SLOT_W / 2, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    tab = box(TAB_S[0], TAB_S[1], -PLATE_W / 2, PLATE_W / 2, -TAB_PROUD, w0 + 0.01)
    for k in range(3):                                                                     # grip ridges
        tab -= box(TAB_S[0] - 0.01, TAB_S[0] + 0.6, -PLATE_W / 2 - 0.1, PLATE_W / 2 + 0.1, -TAB_PROUD + 0.4 + k * 1.0, -TAB_PROUD + 0.8 + k * 1.0)
    p += tab
    p += scyl(1.4, TAB_S[0] - 1.5, TAB_S[0] + 0.01, 0, SPRING_W)                           # spring seat
    return _loc(corner, bd.Pos(ds, 0, 0) * p)


def spring(corner, released=False):
    """Envelope of the steel spring (4 dia), boss face to the tab's seat."""
    s1 = TAB_S[0] - (TRAVEL if released else 0.0)          # 7 mm locked, 3.5 released (free 9, 0.4 wire x 5 coils: solid 2)
    return _loc(corner, scyl(SPRING_D / 2, BOSS_R + 0.1, s1, 0, SPRING_W) - scyl(1.5, BOSS_R, s1 + 0.1, 0, SPRING_W))


# ---------- wheel unit ----------
def wheel_unit(corner, swivel_deg=0.0, dropped=0.0):
    """The detachable caster. swivel_deg turns it on its stem; dropped moves it down (detached)."""
    stem = zcyl(STEM_D / 2, 0, STEM_TOP - 1.0) + \
        bd.Pos(0, 0, STEM_TOP - 1.0) * bd.Cone(STEM_D / 2, STEM_D / 2 - 1.0, 1.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    stem -= zcyl(STEM_D / 2 + 1, GROOVE[0], GROOVE[1]) - zcyl(GROOVE[2] / 2, GROOVE[0], GROOVE[1])
    collar = zcyl(COLLAR_D / 2, -COLLAR_T, 0)
    # arm: from under the collar, angled back to the axle hub that sits between the two wheels
    hub_w = WHEEL_GAP - 0.6
    hub = bd.Pos(-TRAIL, 0, AXLE_W) * bd.Rot(90, 0, 0) * bd.Cylinder(7.5, hub_w)
    strut = bd.loft([bd.Pos(0, 0, -COLLAR_T) * bd.Rectangle(16, hub_w).face(),
                     bd.Pos(-TRAIL, 0, AXLE_W + 4) * bd.Rectangle(12, hub_w).face()])
    axle = bd.Pos(-TRAIL, 0, AXLE_W) * bd.Rot(90, 0, 0) * bd.Cylinder(2.5, WHEEL_GAP + 2 * WHEEL_W - 1)
    unit = stem + collar + strut + hub + axle
    for sgn in (-1, 1):
        tc = sgn * (WHEEL_GAP / 2 + WHEEL_W / 2)
        w = bd.Rot(90, 0, 0) * bd.Cylinder(WHEEL_D / 2, WHEEL_W)
        w = bd.fillet(w.edges(), 3.0)
        w -= bd.Pos(0, sgn * (WHEEL_W / 2), 0) * bd.Rot(90, 0, 0) * bd.Cylinder(7.5, 2.0)             # cap recess
        w += bd.Pos(0, sgn * (WHEEL_W / 2 - 1.0), 0) * bd.Rot(90, 0, 0) * bd.Cylinder(6.5, 1.6)       # hub cap
        unit += bd.Pos(-TRAIL, tc, AXLE_W) * w
    return _loc(corner, bd.Pos(0, 0, -dropped) * bd.Rot(0, 0, swivel_deg) * unit)


def ground():
    return BOTTOM - GROUND_DROP


if __name__ == "__main__":
    b = new_base()
    print("base valid", b.is_valid, len(b.solids()), round(b.volume))
    for c in CORNERS:
        u = wheel_unit(c)
        print(c, CORNERS[c], "unit valid", u.is_valid, "min z", round(u.bounding_box().min.Z, 2))
