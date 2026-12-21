"""Sliding-lid lock for the suitcase -> shelf conversion, built on
3d_printing_combined_manufacture_sliding3.stp (mm, the file's coordinates; z up; same coordinates as sliding2.stp).
sliding3 holds an earlier revision of these parts on the front lid only (runners, stops, a three-piece front frame,
a groove filler) and a reworked back frame; they are replaced by the current parts below, on both lids. The new
frames are made from the original frames of sliding2.stp.

The model shows SHELF MODE: both lids slid TRAVEL down out of the body; they stand on the floor and hold
the body up. SUITCASE MODE: the lids TRAVEL higher, flush with the body's top and bottom.

Per lid side (4 per suitcase), plastic only, no screws:
  frame   : the body frame's rectangular groove becomes a T-slot (an extrusion feature); one 5.4 mm hole
            through the outer side wall for the lock pin, two 3.2 mm holes for the pin housing's pegs and one
            4 mm hole for the stop insert's peg.
  runner  : POM, keyed into the lid rail: a T-slider (keeps the lid in the slot; the shelf-mode pin hole is in
            it) and a strip below it (the suitcase-mode pin hole).
  stop    : POM insert in the slot's lower end; the T-slider lands on it in shelf mode (no over-travel).
  top plug: POM, closes the slot's top end; the T-slider stops under it in suitcase mode.
  lock pin: POM plunger with knob in a POM housing clipped to the frame's outer side face; a moulded spring
            pushes it in. It rides on the runner and drops into a hole at each end of travel. Pull the knob
            to release. The pin carries the shelf load in shear into the frame wall.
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
FRAME_IDX = {"back": 28, "front": 25}  # the original frames, in sliding2.stp (build/solids2.brep)
REPLACED3 = {8, 9, 20, 21, 22, 23, 24, 25, 26}   # sliding3.stp: the earlier lock parts and both frames
MEMBER = 8.95                        # half width of the frame side member

NECK, NECK_U = 4.65, 3.5             # T-slot mouth: half width, depth
HEAD, HEAD_U = 6.65, 11.3            # T-slot chamber: half width, total depth
R_NECK, R_HEAD, R_HEAD_U0, R_HEAD_U1 = 4.45, 6.45, 3.7, 11.1    # runner (0.2 clear); head fills the chamber's depth
SLIDER_Z = (-160.0, -105.0)          # shelf-mode z
STRIP_Z = (-474.0, -160.0)           # ends 2.6 mm above the front lid's new blocks (z -476.6)
STRIP_U = 10.3                       # strip depth: room for the pin hole (u 4.3-9.7) with 0.6 behind it
SLOT_TOP = SLIDER_Z[1] + TRAVEL + 0.3          # 224.3: slider stops 0.3 under the top plug
STOP_Z = (FRAME_Z0, SLIDER_Z[0])                # stop insert: from the bottom bar (it rests on it) up to the slider
PIN_Z, PIN_U, PIN_D, HOLE_D = -140.0, 7.0, 5.0, 5.4   # hole B at -469, 5 mm above the strip's end; pin centred in the 14 mm frame: its hole (u 4.3-9.7) lies in the slot chamber's side wall (u 3.5-11.3), clear of the frame's front edge and inside the housing
PIN_TIP_IN = 2.0                     # engaged tip: 2.0 mm from the slot centre line
PIN_STROKE = 4.85                    # pulled: tip 0.4 clear of the slider's side
HOUSING = dict(z=(PIN_Z - 12.0, PIN_Z + 12.0), u=(1.0, 13.0), t=4.0)   # centred on the pin (u 7) in the 14 mm frame
KNOB_D, KNOB_T = 11.0, 6.0
CHAMFER = 2.5                        # 45 deg lead-in on the slider's lower outer edge (pushes the pin out)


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
    # lead-in chamfer on the outer lower edge of the head
    y_face, s = LIDS[lid]
    xe = xc + o * R_HEAD
    # sketch plane: local x = world x, local y = world z on both lids (the normal is -y; extruded along s explicitly)
    pl = bd.Plane(origin=(0, y_face + s * (R_HEAD_U0 - 0.1), 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    tri = bd.Polygon((xe + 0.01 * o, SLIDER_Z[0] - 0.01), (xe - o * CHAMFER, SLIDER_Z[0] - 0.01), (xe + 0.01 * o, SLIDER_Z[0] + CHAMFER), align=None)
    head -= bd.extrude(pl.location * tri, amount=R_HEAD_U1 - R_HEAD_U0 + 0.2, dir=(0, s, 0))
    sl = xu_box(lid, xc, -R_NECK, R_NECK, -3.0, R_HEAD_U0 + 0.01, *SLIDER_Z) + head
    st = xu_box(lid, xc, -R_NECK, R_NECK, -3.0, STRIP_U, *STRIP_Z)
    r = sl + st
    tip = o * (PIN_TIP_IN - 0.4)      # holes 0.4 deeper than the engaged tip
    r -= x_cyl(lid, xc, HOLE_D, tip, o * (R_HEAD + 1), PIN_U, PIN_Z)              # shelf-mode hole (slider)
    r -= x_cyl(lid, xc, HOLE_D, tip, o * (R_HEAD + 1), PIN_U, PIN_Z - TRAVEL)     # suitcase-mode hole (strip)
    return bd.Pos(0, 0, dz) * r


def stop_insert(lid, side):
    xc, o = SIDES[side]
    cheeks = xu_box(lid, xc, -HEAD, -NECK, NECK_U, HEAD_U, *STOP_Z) + xu_box(lid, xc, NECK, HEAD, NECK_U, HEAD_U, *STOP_Z)
    back = xu_box(lid, xc, -NECK, NECK, STRIP_U + 0.2, HEAD_U, *STOP_Z)
    return cheeks + back            # slid down the slot before the top member goes on; rests on the bottom bar, bonded


def top_plug(lid, side):
    xc, _ = SIDES[side]
    return xu_box(lid, xc, -NECK, NECK, 0.0, NECK_U + 0.01, SLOT_TOP, FRAME_Z1 - 8.5) + \
        xu_box(lid, xc, -HEAD, HEAD, NECK_U, HEAD_U, SLOT_TOP, FRAME_Z1 - 8.5)


def housing(lid, side):
    xc, o = SIDES[side]
    x0 = o * MEMBER
    h = xu_box(lid, xc, *sorted((x0, x0 + o * HOUSING["t"])), *HOUSING["u"], *HOUSING["z"])
    h -= x_cyl(lid, xc, PIN_D + 0.3, x0 - o, x0 + o * (HOUSING["t"] + 1), PIN_U, PIN_Z)   # bore for the pin
    for zp in (HOUSING["z"][0] + 4, HOUSING["z"][1] - 4):                                     # snap pegs
        h += x_cyl(lid, xc, 3.0, x0, x0 - o * 1.8, 10.0, zp)
    return h


def plunger(lid, side, pulled=0.0):
    """Pin + knob; `pulled` = mm drawn out (0 = engaged, PIN_STROKE = clear of the runner)."""
    xc, o = SIDES[side]
    tip = o * PIN_TIP_IN
    x_out = o * (MEMBER + HOUSING["t"] + 1.5)
    p = x_cyl(lid, xc, PIN_D, tip, x_out, PIN_U, PIN_Z)
    p += x_cyl(lid, xc, KNOB_D, x_out, x_out + o * KNOB_T, PIN_U, PIN_Z)
    return bd.Pos(o * pulled, 0, 0) * p


def frame_cuts(lid, side):
    xc, o = SIDES[side]
    c = slot(lid, xc)
    c += x_cyl(lid, xc, HOLE_D, o * (MEMBER + 1), o * (NECK - 0.3), PIN_U, PIN_Z)                    # pin hole, into the slot
    for zp in (HOUSING["z"][0] + 4, HOUSING["z"][1] - 4):
        c += x_cyl(lid, xc, 3.2, o * (MEMBER + 0.1), o * (MEMBER - 2.0), 10.0, zp)                   # housing pegs
    return c


def new_frame(frame, lid):
    out = frame
    for side, (xc, _) in SIDES.items():
        out = out + xu_box(lid, xc, -4.8, 4.8, 0.0, 7.05, FRAME_Z0, SLOT_TOP)     # close the old groove
    for side in SIDES:
        out = out - frame_cuts(lid, side)
    return out


BOTTOM_IDX3 = {"front": 39, "back": 40}   # sliding3.stp: the bar under each frame (the frame's bottom member)


def bottom_bar(bar, lid):
    """The bottom bar with a slot for the runner strip at each side (shelf mode: the strip hangs through it)."""
    for xc, _ in SIDES.values():
        bar = bar - xu_box(lid, xc, -R_NECK - 0.2, R_NECK + 0.2, -0.5, STRIP_U + 0.2, FRAME_Z0 - 40, FRAME_Z0 + 0.01)
    return bar


def load_model():
    return bd.import_brep(str(ROOT / "build" / "solids3.brep")).solids()


_ORIG = {}


def orig_frame(lid):
    """The lid's body frame as it was before the lock (sliding2.stp)."""
    if not _ORIG:
        S2 = bd.import_brep(str(ROOT / "build" / "solids2.brep")).solids()
        _ORIG.update({l: S2[k] for l, k in FRAME_IDX.items()})
    return _ORIG[lid]


def old_runner_bits(S):
    """Parts of sliding3.stp replaced by the current lock parts and frames."""
    return sorted(REPLACED3)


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
    fr = new_frame(orig_frame(lid), lid) & win
    kids = []
    for nm, shp, col in (("frame", fr, "#9fb3c8"), ("runner", runner(lid, side) & win, "#e8a33d"),
                         ("stop", stop_insert(lid, side), "#3d7be8"), ("housing", housing(lid, side), "#2e9e6a"),
                         ("plunger", plunger(lid, side), "#d0402b")):
        shp.label, shp.color = nm, col
        kids.append(shp)
    return bd.Compound(children=kids, label="slide_lock_detail")


if __name__ == "__main__":
    slide_lock_detail()
