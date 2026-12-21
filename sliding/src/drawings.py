"""Drawing set for the sliding-lid lock (DXF per sheet + one PDF), Chinese + English."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "drawings" / "src"))
sys.path.insert(0, str(Path(__file__).parent))
import build123d as bd
from cad.eng_drawing import Sheet
from drawkit import render, write, LAST_NOTES
import slide_lock as M
import extra_body as E
import frame_joint as J

OUT = M.ROOT / "exports"
S = M.load_model()
rm = set(M.old_runner_bits(S))
lid_parts = {lid: [k for k in range(len(S)) if k not in rm and M.is_lid(S[k], lid)] for lid in M.LIDS}
JP = J.build(S)
body = [S[k] for k in range(len(S)) if k not in rm and k not in JP["replaced"] and not any(k in v for v in lid_parts.values())]
body += list(JP["trimmed"].values())   # the panels trimmed clear of the skirt
body += E.load()          # the bottom and the casters
frames = JP["frames"]
GEN = ["POM 除注明外 / POM UNLESS NOTED", "其余尺寸见STEP / OTHER DIMS: SEE STEP"]


def assembly(dz):
    kids = body + list(frames.values())
    for lid in M.LIDS:
        kids += [bd.Pos(0, 0, dz) * S[k] for k in lid_parts[lid]] + [M.runner(lid, sd, dz) for sd in M.SIDES]
        for sd in M.SIDES:
            kids += [M.stop_insert(lid, sd), M.top_plug(lid, sd), M.housing(lid, sd), M.plunger(lid, sd)]
    return bd.Compound(kids)


def first_fit(build, tries):
    last = None
    for args in tries:
        sh, views = build(*args)
        try:
            doc = render([sh], sh.part_number)[0]
        except ValueError as e:
            last = e; continue
        return sh, doc
    raise last


sheets, docs, names = [], [], []

# 1. the two modes, side view
def s1(sc):
    sh = Sheet("A3", scale=sc, title="滑盖 两种形态 TWO MODES", part_number="SL-001", material="—", revision="A",
               notes=["左: 箱子形态 / LEFT: SUITCASE MODE", "右: 置物架形态, 盖板下滑329 / RIGHT: SHELF MODE, LIDS 329 DOWN",
                      "拉出插销, 盖板靠重力滑动 / PULL PINS, GRAVITY SLIDES THE LID", "插销自动落入孔 / PIN SNAPS IN BY ITSELF"])
    a = sh.view(assembly(M.TRAVEL), "right", at=(110, 175), hidden=False, label="箱子形态 SUITCASE MODE")
    b = sh.view(assembly(0.0), "right", at=(270, 175), hidden=False, label="置物架形态 SHELF MODE")
    y0 = M.LIDS["back"][0] + 20
    b.dim((7172.95, y0, -549.0), (7172.95, y0, 280.0), orientation="v", text="829")
    a.dim((7172.95, y0, -280.0), (7172.95, y0, 280.0), orientation="v", text="560")
    return sh, (a, b)
sh, doc = first_fit(s1, [(0.2,), (0.1,)]); sheets.append(sh); docs.append(doc); names.append("SL-001_modes")

# 2. section through the lock (z = pin height), one corner
lid, sd = "back", "L"
xc, o = M.SIDES[sd]
def corner_slice(z, h=0.2):
    win = bd.Pos(xc - 22, M.LIDS[lid][0] - 26, z - h / 2) * bd.Box(44, 36, h, align=(bd.Align.MIN,) * 3)
    parts = [frames[lid] & win, M.runner(lid, sd) & win, M.plunger(lid, sd) & win, M.housing(lid, sd) & win]
    lidc = [S[k] & win for k in lid_parts[lid] if S[k].bounding_box().min.Z <= z <= S[k].bounding_box().max.Z]
    return bd.Compound([p for p in parts + lidc if p is not None and p.solids()])
def s2(sc):
    sh = Sheet("A3", scale=sc, title="锁销截面 LOCK SECTION A-A", part_number="SL-002", material="—", revision="B",
               notes=["截面A-A: 插销高度 (置物架形态) / A-A AT PIN HEIGHT, SHELF MODE",
                      "截面B-B: 滑条 / B-B THROUGH THE STRIP", "T形槽为型材一体成型 / T-SLOT IS PART OF THE EXTRUSION",
                      "间隙0.2 / CLEARANCES 0.2",
                      f"插销居中于14框厚 (u={M.PIN_U:g}) / PIN CENTRED IN THE 14 FRAME (u={M.PIN_U:g})"] + GEN)
    a = sh.view(corner_slice(M.PIN_Z), "top", at=(120, 180), label=f"A-A  {sc:g}:1", hidden=False)
    b = sh.view(corner_slice(-300.0), "top", at=(300, 180), label=f"B-B  {sc:g}:1", hidden=False)
    yf, s = M.LIDS[lid]
    y = lambda u: yf + s * u
    z = M.PIN_Z
    a.dim((xc - M.NECK, y(0), z), (xc + M.NECK, y(0), z), orientation="h", text="9.3")
    a.dim((xc - M.HEAD, y(M.HEAD_U), z), (xc + M.HEAD, y(M.HEAD_U), z), orientation="h", text="13.3")
    a.dim((xc + M.MEMBER, y(0), z), (xc + M.MEMBER, y(M.HEAD_U), z), orientation="v", text="11.3")
    a.dim((xc + M.MEMBER, y(0), z), (xc + M.MEMBER, y(M.NECK_U), z), orientation="v", offset=6, text="3.5")
    a.dim((xc - M.MEMBER, y(0), z), (xc - M.MEMBER, y(M.PIN_U), z), orientation="v", offset=-50, text=f"{M.PIN_U:g}")
    a.note("Ø5 插销 PIN", (xc - 6.0, y(M.PIN_U), z), offset=(8, -48))
    b.dim((xc - M.R_NECK, y(0), -300), (xc + M.R_NECK, y(0), -300), orientation="h", text="8.9")
    return sh, (a, b)
sh, doc = first_fit(s2, [(4,), (3,), (2,)]); sheets.append(sh); docs.append(doc); names.append("SL-002_section")

# 3. runner
def s3(sc):
    r = M.runner(lid, sd)
    b = r.bounding_box()
    sh = Sheet("A3", scale=sc, title="滑块导条 RUNNER (×4)", part_number="SL-101", material="POM", revision="A",
               general_tolerance="ISO 2768-m",
               notes=["燕尾键插入盖板侧框槽 / DOVETAIL KEY SLIDES INTO THE LID RAIL", "左右镜像各2件 / 2 LEFT + 2 RIGHT (MIRRORED)",
                      "孔A: 置物架锁孔, 孔B: 箱子锁孔 / HOLE A: SHELF LOCK, HOLE B: SUITCASE LOCK"] + GEN)
    rr = bd.Pos(-b.min.X, -b.min.Y, -b.min.Z) * r
    v = sh.view(rr, "front", at=(150, 160), label="FRONT")
    w = sh.view(rr, "right", at=(300, 160), label="RIGHT")
    bb = rr.bounding_box()
    v.dim((0, 0, 0), (0, 0, bb.max.Z), orientation="v", text=f"{bb.size.Z:.0f}")
    v.dim((0, 0, bb.max.Z), (bb.max.X, 0, bb.max.Z), orientation="h", text=f"{bb.size.X:.1f}")
    zA = M.PIN_Z - b.min.Z; zB = M.PIN_Z - M.TRAVEL - b.min.Z
    v.dim((bb.max.X, 0, zB), (bb.max.X, 0, zA), orientation="v", text=f"{M.TRAVEL:g}")
    v.note("孔A HOLE A Ø5.4", (bb.max.X, 0, zA), offset=(12, 6))
    v.note("孔B HOLE B Ø5.4", (bb.max.X, 0, zB), offset=(12, -6))
    return sh, (v, w)
sh, doc = first_fit(s3, [(0.5,), (0.4,)]); sheets.append(sh); docs.append(doc); names.append("SL-101_runner")

# 4. small parts
def s4(sc):
    sh = Sheet("A3", scale=sc, title="锁件 LOCK PARTS", part_number="SL-102", material="POM", revision="A",
               general_tolerance="ISO 2768-m",
               notes=["每件×4 / EACH ×4", "插销座卡入框侧2个Ø3.2孔 / HOUSING CLIPS INTO 2 Ø3.2 HOLES",
                      "插销弹簧为一体注塑弹片 / PIN SPRING: MOULDED PLASTIC LEAF", "拉出行程4.85 / PULL STROKE 4.85"] + GEN)
    items = [("止动块 STOP", M.stop_insert(lid, sd), (60, 200)), ("插销座 HOUSING", M.housing(lid, sd), (150, 200)),
             ("插销 PIN + KNOB", M.plunger(lid, sd), (245, 200)), ("堵头 TOP PLUG", M.top_plug(lid, sd), (350, 175))]
    vs = []
    for lab, shp, at in items:
        b = shp.bounding_box()
        v = sh.view(bd.Pos(-b.min.X, -b.min.Y, -b.min.Z) * shp, "iso", at=at, label=lab, hidden=False)
        vs.append(v)
    return sh, vs
sh, doc = first_fit(s4, [(2,), (1.5,)]); sheets.append(sh); docs.append(doc); names.append("SL-102_small_parts")

# 5. frame-to-shell joint: section through the hidden skirt (front frame, left side) at z = 30
def s5(sc):
    lid5, sd5 = "front", "L"
    xo = 7164.04
    xs = J.SHELL_IN[0] + J.GAP                 # skirt's outer face (towards the shell)
    def cut(x0, z0, dx, dz):
        win = bd.Pos(x0, -1160, z0) * bd.Box(dx, 45, dz, align=(bd.Align.MIN,) * 3)
        parts = [frames[lid5] & win, S[J.SHELL] & win, M.runner(lid5, sd5) & win] + [t & win for t in JP["trimmed"].values()]
        return bd.Compound([p for p in parts if p is not None and p.solids()])
    sh = Sheet("A3", scale=sc, title="框体粘接 FRAME BOND", part_number="SL-003", material="6061-T6 / PC", revision="C",
               notes=["箱体不作任何改动 (成品箱体) / SHELL UNCHANGED (READY-MADE)",
                      f"内藏裙边{J.SKIRT_T:g}厚, 插入箱内{J.SKIRT_L:g}, 胶缝{J.GAP:g} / HIDDEN INNER SKIRT {J.SKIRT_T:g} THICK, {J.SKIRT_L:g} INTO SHELL, {J.GAP:g} GAP",
                      "弹性结构胶 (MS或PU, 配PC底涂) 或VHB泡棉胶带 / MS OR PU ADHESIVE WITH PC PRIMER, OR VHB TAPE",
                      "勿用环氧/502 (会使PC开裂) / NO EPOXY OR CA (CRACKS PC)",
                      "两侧, 圆角及顶部同此截面 / SAME SECTION ALONG SIDES, CORNERS, TOP",
                      f"内板边缘离裙边{J.CLEAR:g} / INNER PANELS TRIMMED {J.CLEAR:g} CLEAR OF SKIRT",
                      f"框体3件: 顶梁+2侧梁, z={J.SPLIT_Z:g}对接粘接 / FRAME: TOP + 2 SIDE MEMBERS, BUTT-BONDED AT z={J.SPLIT_Z:g}",
                      f"顶部锁扣处裙边开口 / SKIRT NOTCHED AT THE 2 TOP LATCHES ({J.NOTCH:g} CLEAR)"] + GEN)
    a = sh.view(cut(xo - 4, 29.9, 30, 0.2), "top", at=(200, 190), label=f"截面 C-C (z=30)  {sc:g}:1", hidden=False)
    y0 = J.BODY_FACE[lid5][0]
    a.dim((xs + J.SKIRT_T, y0, 30), (xs + J.SKIRT_T, y0 + J.SKIRT_L, 30), orientation="v", offset=8, text=f"{J.SKIRT_L:g}")
    a.dim((J.SHELL_IN[0], y0 + 12, 30), (xs, y0 + 12, 30), orientation="h", offset=-4, text=f"{J.GAP:g}")
    a.note("内藏裙边 HIDDEN SKIRT", (xs + J.SKIRT_T / 2, y0 + J.SKIRT_L * 0.8, 30), offset=(20, 14))
    a.note("箱体 SHELL (不改 UNCHANGED)", (xo + 2.0, y0 + J.SKIRT_L + 6, 30), offset=(-30, 10))
    return sh, (a,)
sh, doc = first_fit(s5, [(4,), (3,), (2,)]); sheets.append(sh); docs.append(doc); names.append("SL-003_frame_joint")

for n in LAST_NOTES:
    print("note:", n)
write(docs, sheets, OUT / "PDF" / "sliding_lid_lock.pdf", [OUT / "DXF" / f"{n}.dxf" for n in names])
print("wrote", len(sheets), "sheets")
