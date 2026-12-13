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

OUT = M.ROOT / "exports"
S = M.load_model()
rm = set(M.old_runner_bits(S))
lid_parts = {lid: [k for k in range(len(S)) if k not in rm and M.is_lid(S[k], lid)] for lid in M.LIDS}
body = [S[k] for k in range(len(S)) if k not in rm and k not in M.FRAME_IDX.values() and not any(k in v for v in lid_parts.values())]
body += E.load()          # the bottom and the casters
frames = {lid: M.new_frame(S[M.FRAME_IDX[lid]], lid) for lid in M.LIDS}
GEN = ["POM 除注明外 / POM UNLESS NOTED", "其余尺寸见STEP / OTHER DIMS: SEE STEP"]


def assembly(dz):
    kids = body + list(frames.values())
    for lid in M.LIDS:
        kids += [bd.Pos(0, 0, dz) * S[k] for k in lid_parts[lid]] + [M.runner(lid, sd, dz) for sd in M.SIDES]
        for sd in M.SIDES:
            kids += [M.stop_insert(lid, sd), M.top_plug(lid, sd)] + [f(lid, sd, *a) for w in M.PINS for f, a in
                                                                     ((M.housing, (w,)), (M.plunger, (0.0, w)))]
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
                      "每侧上下两个插销 / TWO PINS PER SIDE, UPPER + LOWER", "插销自动落入滑块孔 / PIN SNAPS INTO THE SLIDER"])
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
    win = bd.Pos(xc - 22, 50 + M.DY, z - h / 2) * bd.Box(44, 50, h, align=(bd.Align.MIN,) * 3)
    parts = [frames[lid] & win, M.runner(lid, sd) & win, M.plunger(lid, sd) & win, M.housing(lid, sd) & win, M.stop_insert(lid, sd) & win]
    lidc = [S[k] & win for k in lid_parts[lid] if S[k].bounding_box().min.Z <= z <= S[k].bounding_box().max.Z]
    return bd.Compound([p for p in parts + lidc if p is not None and p.solids()])
def s2(sc):
    sh = Sheet("A3", scale=sc, title="锁销截面 LOCK SECTION A-A", part_number="SL-002", material="—", revision="A",
               notes=["截面A-A: 下插销高度 (置物架形态) / A-A AT LOWER PIN, SHELF MODE",
                      "插销完全在滑块头内, 上下壁厚1.1 / PIN WHOLLY IN THE SLIDER HEAD, 1.1 WALLS",
                      "T形槽为型材一体成型 / T-SLOT IS PART OF THE EXTRUSION", "间隙0.2 / CLEARANCES 0.2"] + GEN)
    a = sh.view(corner_slice(M.PIN_Z), "top", at=(160, 180), label=f"A-A  {sc:g}:1", hidden=False)
    yf, s = M.LIDS[lid]
    y = lambda u: yf + s * u
    z = M.PIN_Z
    a.dim((xc - M.NECK, y(0), z), (xc + M.NECK, y(0), z), orientation="h", text="9.3")
    a.dim((xc - M.HEAD, y(M.HEAD_U), z), (xc + M.HEAD, y(M.HEAD_U), z), orientation="h", text="13.3")
    a.dim((xc + M.MEMBER, y(0), z), (xc + M.MEMBER, y(M.HEAD_U), z), orientation="v", text="11.3")
    a.dim((xc + M.MEMBER, y(0), z), (xc + M.MEMBER, y(M.NECK_U), z), orientation="v", offset=6, text="3.5")
    a.dim((xc - M.MEMBER - 6, y(0), z), (xc - M.MEMBER - 6, y(M.PIN_U), z), orientation="v", text=f"{M.PIN_U:g}")
    a.note("Ø5 插销 PIN", (xc - 6.0, y(M.PIN_U), z), offset=(-25, 18))
    a.note(f"滑块头 SLIDER HEAD {M.R_HEAD_U1 - M.R_HEAD_U0:.1f}", (xc + 3.0, y(M.R_HEAD_U1 - 0.5), z), offset=(25, -18))
    return sh, (a,)
sh, doc = first_fit(s2, [(4,), (3,), (2,)]); sheets.append(sh); docs.append(doc); names.append("SL-002_section")

# 3. runner
def s3(sc):
    r = M.runner(lid, sd)
    b = r.bounding_box()
    sh = Sheet("A3", scale=sc, title="滑块导条 RUNNER (×4)", part_number="SL-101", material="POM", revision="A",
               general_tolerance="ISO 2768-m",
               notes=["燕尾键插入盖板侧框槽 / DOVETAIL KEY SLIDES INTO THE LID RAIL", "左右镜像各2件 / 2 LEFT + 2 RIGHT (MIRRORED)",
                      "孔: 两种形态共用 / ONE HOLE, BOTH MODES", "两端45°导角2.5 / 45 DEG RAMPS 2.5 AT BOTH ENDS"] + GEN)
    rr = bd.Pos(-b.min.X, -b.min.Y, -b.min.Z) * r
    v = sh.view(rr, "front", at=(140, 170), label="FRONT")
    w = sh.view(rr, "right", at=(290, 170), label="RIGHT")
    bb = rr.bounding_box()
    v.dim((0, 0, 0), (0, 0, bb.max.Z), orientation="v", text=f"{bb.size.Z:.0f}")
    v.dim((0, 0, bb.max.Z), (bb.max.X, 0, bb.max.Z), orientation="h", text=f"{bb.size.X:.1f}")
    zA = M.PIN_Z - b.min.Z
    v.dim((bb.max.X, 0, 0), (bb.max.X, 0, zA), orientation="v", text=f"{zA:.0f}")
    v.note("孔 HOLE Ø5.4", (bb.max.X, 0, zA), offset=(14, 8))
    w.dim((0, 0, bb.max.Z), (0, bb.max.Y, bb.max.Z), orientation="h", text=f"{bb.size.Y:.1f}")
    return sh, (v, w)
sh, doc = first_fit(s3, [(2,), (1.5,), (1,)]); sheets.append(sh); docs.append(doc); names.append("SL-101_runner")

# 4. small parts
def s4(sc):
    sh = Sheet("A3", scale=sc, title="锁件 LOCK PARTS", part_number="SL-102", material="POM", revision="A",
               general_tolerance="ISO 2768-m",
               notes=["止动块/堵头×4, 插销/插销座×8 / STOP, PLUG ×4; PIN, HOUSING ×8", "插销座卡入框侧2个Ø3.2孔 / HOUSING CLIPS INTO 2 Ø3.2 HOLES",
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

for n in LAST_NOTES:
    print("note:", n)
write(docs, sheets, OUT / "PDF" / "sliding_lid_lock.pdf", [OUT / "DXF" / f"{n}.dxf" for n in names])
print("wrote", len(sheets), "sheets")
