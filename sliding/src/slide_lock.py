"""Sliding-lid lock for the suitcase -> shelf conversion, built on
3d_printing_combined_manufacture_sliding2.stp (mm, the file's coordinates; z up).

The model shows SHELF MODE: both lids slid TRAVEL down out of the body; they stand on the floor and hold
the body up. SUITCASE MODE: the lids TRAVEL higher, flush with the body's top and bottom.

Per lid side (4 per suitcase), plastic only, no screws:
  frame   : the body frame's rectangular groove becomes a T-slot (an extrusion feature); one 5.4 mm hole
            through the outer side wall for the lock pin, two 3.2 mm holes for the pin housing's pegs and one
            4 mm hole for the stop insert's peg.
  runner  : POM T-slider, keyed into the lid rail; keeps the lid in the slot. Its head fills the slot's chamber
            and holds the one pin hole, so the pin sits wholly inside the slider.
  stop    : POM insert in the slot's lower end; the T-slider lands on it in shelf mode (no over-travel).
  top plug: POM, closes the slot's top end; the T-slider stops under it in suitcase mode.
  lock pins: two per frame side: the LOWER pin holds the slider in shelf mode, the UPPER pin (TRAVEL higher)
            in suitcase mode; both go into the same hole in the slider. POM plunger with knob in a POM housing
            clipped to the frame's outer side face; a moulded spring pushes it in; ramps on the slider's ends push
            it aside as the slider arrives. Pull the knob to release. The lower pins carry the shelf load in
            shear into the frame wall.
Coordinates: x across, u = depth from the lid/frame contact face into the frame, z up.
"""
import math
import build123d as bd
from cad import model
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAVEL = 329.0                      # lid flush with the body top (280) and its rail end with the body bottom
FRAME_Z0, FRAME_Z1 = -182.4, 280.0
SIDES = {"L": (7172.95, -1), "R": (7476.55, +1)}     # slot centre line, outer side (-x on the left, +x on the right)
DY = -1020.0                         # sliding2.stp sits 1020 mm further along -y than sliding.stp
LIDS = {"back": (78.3 + DY, -1), "front": (-134.465 + DY, +1)}  # contact face y (just clear of the lid rails), +u in y
FRAME_IDX = {"back": 28, "front": 25}
MEMBER = 8.95                        # half width of the frame side member

NECK, NECK_U = 4.65, 3.5             # T-slot mouth: half width, depth
HEAD, HEAD_U = 6.65, 11.3            # T-slot chamber: half width, total depth
R_NECK, R_HEAD, R_HEAD_U0, R_HEAD_U1 = 4.45, 6.45, 3.7, 10.9    # runner (0.2 clear; 0.4 from the slot's back)
SLIDER_Z = (-160.0, -105.0)          # shelf-mode z
SLOT_TOP = SLIDER_Z[1] + TRAVEL + 0.3          # 224.3: slider stops 0.3 under the top plug
STOP_Z = (-168.0, SLIDER_Z[0])                  # stop insert
PIN_Z, PIN_U, PIN_D, HOLE_D = -140.0, 7.3, 5.0, 5.4   # lower pin (shelf mode); centred in the slider's head
PINS = {"lower": PIN_Z, "upper": PIN_Z + TRAVEL}      # the upper pin holds the slider in suitcase mode
PIN_TIP_IN = 2.0                     # engaged tip: 2.0 mm from the slot centre line
PIN_STROKE = 4.85                    # pulled: tip 0.4 clear of the slider's side
HOUSING = dict(dz=12.0, u=(0.6, 13.5), t=4.0)          # +- dz about the pin
KNOB_D, KNOB_T = 11.0, 6.0
CHAMFER = 2.5                        # 45 deg lead-in on the slider's outer top and bottom edges (pushes a pin out)


def xu_box(lid, xc, x0, x1, u0, u1, z0, z1):
    y_face, s = LIDS[lid]
    ya, yb = sorted((y_face + s * u0, y_face + s * u1))
    return bd.Pos(xc + x0, ya, z0) * bd.Box(x1 - x0, yb - ya, z1 - z0, align=(bd.Align.MIN,) * 3)


def x_cyl(lid, xc, d, x0, x1, u, z):
    """Cylinder along x from xc+x0 to xc+x1 at depth u, height z."""
    y_face, s = LIDS[lid]
    a, b = sorted((x0, x1))
    return bd.Pos(xc + (a + b) / 2, y_face + s * u, z) * bd.Rot(0, 90, 0) * bd.Cylinder(d / 2, b - a)


def slot(lid, xc, z0=FRAME_Z0 - 1, z1=SLOT_TOP):
    return xu_box(lid, xc, -NECK, NECK, -0.5, NECK_U + 0.01, z0, z1) + xu_box(lid, xc, -HEAD, HEAD, NECK_U, HEAD_U, z0, z1)


def runner(lid, side, dz=0.0):
    xc, o = SIDES[side]
    head = xu_box(lid, xc, -R_HEAD, R_HEAD, R_HEAD_U0, R_HEAD_U1, *SLIDER_Z)
    y_face, s = LIDS[lid]
    xe = xc + o * R_HEAD
    pl = bd.Plane(origin=(0, y_face + s * (R_HEAD_U0 - 0.1), 0), x_dir=(1, 0, 0), z_dir=(0, s, 0))
    for z_end, sgn in ((SLIDER_Z[0], 1), (SLIDER_Z[1], -1)):         # lead-in ramps at both ends
        tri = bd.Polygon((xe + 0.01 * o, z_end - 0.01 * sgn), (xe - o * CHAMFER, z_end - 0.01 * sgn),
                         (xe + 0.01 * o, z_end + sgn * CHAMFER), align=None)
        head -= bd.extrude(pl.location * tri, amount=R_HEAD_U1 - R_HEAD_U0 + 0.2, dir=(0, s, 0))
    r = xu_box(lid, xc, -R_NECK, R_NECK, -3.0, R_HEAD_U0 + 0.01, *SLIDER_Z) + head
    r -= x_cyl(lid, xc, HOLE_D, o * (PIN_TIP_IN - 0.4), o * (R_HEAD + 1), PIN_U, PIN_Z)     # the one pin hole
    return bd.Pos(0, 0, dz) * r


def stop_insert(lid, side):
    """Fills the slot's lower end under the slider: the slider lands on it in shelf mode."""
    xc, o = SIDES[side]
    body = xu_box(lid, xc, -NECK, NECK, 0.0, NECK_U + 0.01, *STOP_Z) + xu_box(lid, xc, -HEAD, HEAD, NECK_U, HEAD_U, *STOP_Z)
    peg = xu_box(lid, xc, -1.9, 1.9, HEAD_U, 13.6, STOP_Z[0] + 2, STOP_Z[0] + 5.8)
    return body + peg


def top_plug(lid, side):
    xc, _ = SIDES[side]
    return xu_box(lid, xc, -NECK, NECK, 0.0, NECK_U + 0.01, SLOT_TOP, FRAME_Z1 - 8.5) + \
        xu_box(lid, xc, -HEAD, HEAD, NECK_U, HEAD_U, SLOT_TOP, FRAME_Z1 - 8.5)


def housing(lid, side, which="lower"):
    xc, o = SIDES[side]
    zp0 = PINS[which]
    x0 = o * MEMBER
    h = xu_box(lid, xc, *sorted((x0, x0 + o * HOUSING["t"])), *HOUSING["u"], zp0 - HOUSING["dz"], zp0 + HOUSING["dz"])
    h -= x_cyl(lid, xc, PIN_D + 0.3, x0 - o, x0 + o * (HOUSING["t"] + 1), PIN_U, zp0)     # bore for the pin
    for zp in (zp0 - HOUSING["dz"] + 4, zp0 + HOUSING["dz"] - 4):                       # snap pegs
        h += x_cyl(lid, xc, 3.0, x0, x0 - o * 1.8, 3.0, zp)
    return h


def plunger(lid, side, pulled=0.0, which="lower"):
    """Pin + knob; `pulled` = mm drawn out (0 = engaged, PIN_STROKE = clear of the runner)."""
    xc, o = SIDES[side]
    zp = PINS[which]
    tip = o * PIN_TIP_IN
    x_out = o * (MEMBER + HOUSING["t"] + 1.5)
    p = x_cyl(lid, xc, PIN_D, tip, x_out, PIN_U, zp)
    p += x_cyl(lid, xc, KNOB_D, x_out, x_out + o * KNOB_T, PIN_U, zp)
    return bd.Pos(o * pulled, 0, 0) * p


def frame_cuts(lid, side):
    xc, o = SIDES[side]
    c = slot(lid, xc)
    for zp0 in PINS.values():
        c += x_cyl(lid, xc, HOLE_D, o * (MEMBER + 1), o * (HEAD - 0.5), PIN_U, zp0)                   # pin hole, into the chamber
        for zp in (zp0 - HOUSING["dz"] + 4, zp0 + HOUSING["dz"] - 4):
            c += x_cyl(lid, xc, 3.2, o * (MEMBER + 0.1), o * (MEMBER - 2.0), 3.0, zp)                 # housing pegs
    c += xu_box(lid, xc, -2.0, 2.0, HEAD_U - 0.1, 13.7, STOP_Z[0] + 1.9, STOP_Z[0] + 5.9)          # stop peg
    return c


def new_frame(frame, lid):
    out = frame
    for side, (xc, _) in SIDES.items():
        out = out + xu_box(lid, xc, -4.8, 4.8, 0.0, 7.05, FRAME_Z0, SLOT_TOP)     # close the old groove
    for side in SIDES:
        out = out - frame_cuts(lid, side)
    return out


def load_model():
    return bd.import_brep(str(ROOT / "build" / "solids2.brep")).solids()


def old_runner_bits(S):
    """The rectangular runner strips and blocks of the original design (removed)."""
    out = []
    for k, s in enumerate(S):
        b = s.bounding_box()
        if abs(b.size.X - 8.9) < 0.15 and b.size.Y <= 7.05 and \
                any(abs((b.min.X + b.max.X) / 2 - xc) < 0.6 for xc, _ in SIDES.values()) and \
                (71.2 + DY <= b.min.Y <= 78.4 + DY or -134.6 + DY <= b.max.Y <= -127.4 + DY):
            out.append(k)
    return out


def is_lid(s, lid):
    b = s.bounding_box()
    cy, cz = (b.min.Y + b.max.Y) / 2, (b.min.Z + b.max.Z) / 2
    on_side = cy > -28 + DY if lid == "back" else cy < -28 + DY
    return on_side and ((b.min.Y >= 76.5 + DY or b.max.Y <= -132.5 + DY) and b.max.Z <= -40 or cz < -300)


@model
def slide_lock_detail():
    """One corner (back lid, left side) in shelf mode."""
    lid, side = "back", "L"
    xc, _ = SIDES[side]
    S = load_model()
    win = bd.Pos(xc - 25, 40 + DY, -200) * bd.Box(50, 70, 120, align=(bd.Align.MIN,) * 3)
    fr = new_frame(S[FRAME_IDX[lid]], lid) & win
    kids = []
    for nm, shp, col in (("frame", fr, "#9fb3c8"), ("runner", runner(lid, side) & win, "#e8a33d"),
                         ("stop", stop_insert(lid, side), "#3d7be8"), ("housing", housing(lid, side), "#2e9e6a"),
                         ("plunger", plunger(lid, side), "#d0402b")):
        shp.label, shp.color = nm, col
        kids.append(shp)
    return bd.Compound(children=kids, label="slide_lock_detail")


if __name__ == "__main__":
    slide_lock_detail()
