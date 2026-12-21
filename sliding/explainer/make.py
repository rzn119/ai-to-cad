"""Writes explainer/index.html: to-scale diagrams of the slider, strip, stop insert, pin and ramp.
Dimensions are the model's (src/slide_lock.py), copied here."""
NECK, NECK_U, HEAD, HEAD_U = 4.65, 3.5, 6.65, 11.3
R_NECK, R_HEAD, H0, H1 = 4.45, 6.45, 3.7, 11.1
STRIP_U, MEMBER, DEPTH = 10.3, 8.95, 14.1
STOP_Z, SLIDER_Z, FRAME_Z0 = (-182.4, -160.0), (-160.0, -105.0), -182.4
PIN_Z, PIN_U, PIN_D, TIP = -140.0, 7.0, 5.0, 2.0
CHAMFER = 2.5

def poly(pts, cls, extra=""):
    return f'<polygon class="{cls}" points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" {extra}/>'
def rect(x0, y0, x1, y1, cls, extra=""):
    return f'<rect class="{cls}" x="{min(x0,x1):.1f}" y="{min(y0,y1):.1f}" width="{abs(x1-x0):.1f}" height="{abs(y1-y0):.1f}" {extra}/>'
def text(x, y, s, cls="lbl", anchor="start"):
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}">{s}</text>'
def line(x0, y0, x1, y1, cls="lead"):
    return f'<line class="{cls}" x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}"/>'

# ---------- 1. cross-sections (x across, u down into the frame; lid on top) ----------
def section(kind):
    S, ox, oy = 8.0, 215, 185          # px per mm, origin (slot centre, contact face)
    X = lambda x: ox + x * S
    U = lambda u: oy + u * S
    L = lambda x, y, t, c="lbl big", a="start": text(x, y, t, c, a)
    g = []
    g.append(rect(X(-MEMBER), U(-20), X(MEMBER), U(0), "lid"))
    g.append(poly([(X(-MEMBER), U(0)), (X(-NECK), U(0)), (X(-NECK), U(NECK_U)), (X(-HEAD), U(NECK_U)), (X(-HEAD), U(HEAD_U)),
                   (X(HEAD), U(HEAD_U)), (X(HEAD), U(NECK_U)), (X(NECK), U(NECK_U)), (X(NECK), U(0)), (X(MEMBER), U(0)),
                   (X(MEMBER), U(DEPTH)), (X(-MEMBER), U(DEPTH))], "frame"))
    g.append(L(X(0), U(-12), "lid rail", "lbl big", "middle"))
    g.append(L(X(0), U(DEPTH) + 24, "body frame", "lbl big muted", "middle"))
    if kind == "slider":
        g.append(poly([(X(-R_NECK), U(-3)), (X(R_NECK), U(-3)), (X(R_NECK), U(H0)), (X(R_HEAD), U(H0)), (X(R_HEAD), U(H1)),
                       (X(-R_HEAD), U(H1)), (X(-R_HEAD), U(H0)), (X(-R_NECK), U(H0))], "runner"))
        g.append(rect(X(-MEMBER - 4), U(1.0), X(-MEMBER), U(13.0), "fixed"))
        g.append(rect(X(-MEMBER - 10.5), U(PIN_U - 5.5), X(-MEMBER - 4.5), U(PIN_U + 5.5), "pin"))
        g.append(rect(X(-MEMBER - 4.5), U(PIN_U - PIN_D / 2), X(-TIP), U(PIN_U + PIN_D / 2), "pin"))
        g.append(L(X(10.5), U(0.5), "neck 8.9")); g.append(line(X(10.3), U(0), X(R_NECK + 0.3), U(1.5)))
        g.append(L(X(10.5), U(6.0), "head 12.9")); g.append(line(X(10.3), U(5.5), X(R_HEAD), U(5.3)))
        g.append(L(X(-MEMBER - 7.5), U(PIN_U + 9.5), "pin", "lbl big", "middle"))
    else:
        g.append(poly([(X(-HEAD), U(NECK_U)), (X(-NECK), U(NECK_U)), (X(-NECK), U(STRIP_U + 0.2)), (X(NECK), U(STRIP_U + 0.2)),
                       (X(NECK), U(NECK_U)), (X(HEAD), U(NECK_U)), (X(HEAD), U(HEAD_U)), (X(-HEAD), U(HEAD_U))], "fixed"))
        g.append(rect(X(-R_NECK), U(-3), X(R_NECK), U(STRIP_U), "runner"))
        g.append(L(X(10.5), U(0.5), "strip 8.9")); g.append(line(X(10.3), U(0), X(R_NECK), U(2)))
        g.append(L(X(10.5), U(7.5), "stop cheeks")); g.append(line(X(10.3), U(7.0), X(5.8), U(6.0)))
        if kind == "full_t":
            for sgn in (-1, 1):
                a, b = sorted((sgn * NECK, sgn * R_HEAD))
                g.append(rect(X(a), U(H0), X(b), U(H1), "clash"))
            g.append(rect(X(-R_HEAD), U(H0), X(R_HEAD), U(H1), "ghost"))
            g.append(L(X(10.5), U(3.6), "T-head hits", "lbl big warn"))
    return "".join(g)


def svg(body, w, h, label):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{body}</svg>'

sec_a = svg(section("slider"), 430, 360, "Cross-section at the slider: T-shaped runner in the T-slot, with the pin")
sec_b = svg(section("stop"), 430, 360, "Cross-section at the stop insert: the narrow strip passes between the cheeks")
sec_c = svg(section("full_t"), 430, 360, "Cross-section at the stop insert if the runner were T-shaped: the head hits the cheeks")

# ---------- 2. side elevation near the frame bottom, shelf mode (x across, z up) ----------
def elevation():
    S, ox, oz = 4.0, 150, -95      # px/mm; x origin at slot centre; top of view at z = -95
    X = lambda x: ox + x * S
    Z = lambda z: 20 + (oz - z) * S
    g = []
    # frame: chamber (dashed) and mouth, above the frame's bottom end
    g.append(rect(X(-MEMBER), Z(oz), X(MEMBER), Z(FRAME_Z0), "frame faint"))
    g.append(rect(X(-HEAD), Z(oz), X(HEAD), Z(FRAME_Z0), "slotchamber"))
    g.append(line(X(-MEMBER - 3), Z(FRAME_Z0), X(MEMBER + 3), Z(FRAME_Z0), "edge"))
    g.append(text(X(MEMBER + 4), Z(FRAME_Z0) + 4, "frame bottom end (bottom bar below, slotted for the strip)", "lbl muted"))
    # stop cheeks
    for sgn in (-1, 1):
        a, b = sorted((sgn * NECK, sgn * HEAD))
        g.append(rect(X(a), Z(STOP_Z[1]), X(b), Z(STOP_Z[0]), "fixed"))
    # strip (continues down past the frame end) and slider with its ramp on the outer (left) lower corner
    g.append(rect(X(-R_NECK), Z(SLIDER_Z[0]), X(R_NECK), Z(-205), "runner"))
    z0, z1 = SLIDER_Z
    g.append(poly([(X(-R_HEAD), Z(z1)), (X(R_HEAD), Z(z1)), (X(R_HEAD), Z(z0)), (X(-R_HEAD + CHAMFER), Z(z0)),
                   (X(-R_HEAD), Z(z0 + CHAMFER))], "runner"))
    # hole A and the pin (seen side-on: it comes in from the left)
    g.append(rect(X(-R_HEAD - 0.1), Z(PIN_Z + 2.7), X(-TIP + 0.4), Z(PIN_Z - 2.7), "hole"))
    g.append(rect(X(-MEMBER - 10.5), Z(PIN_Z + 5.5), X(-MEMBER - 4.5), Z(PIN_Z - 5.5), "pin"))
    g.append(rect(X(-MEMBER - 4.5), Z(PIN_Z + 2.5), X(-TIP), Z(PIN_Z - 2.5), "pin"))
    # labels
    g.append(text(X(MEMBER + 4), Z(-128), "T-slider (wide head)", "lbl"))
    g.append(text(X(MEMBER + 4), Z(-140) + 4, "hole A + pin: shelf lock", "lbl"))
    g.append(text(X(MEMBER + 4), Z(-163) + 4, "head lands on the stop cheeks", "lbl"))
    g.append(line(X(MEMBER + 3.5), Z(-163), X(HEAD), Z(-161)))
    g.append(text(X(MEMBER + 4), Z(-194), "strip (narrow) passes between", "lbl"))
    g.append(text(X(MEMBER + 4), Z(-194) + 15, "the cheeks, out of the frame", "lbl"))
    g.append(line(X(MEMBER + 3.5), Z(-192), X(R_NECK), Z(-176)))
    g.append(text(X(-MEMBER - 12), Z(-150) + 4, "ramp", "lbl warn", "end"))
    g.append(line(X(-MEMBER - 11.5), Z(-150), X(-R_HEAD + 0.6), Z(z0 + 0.8)))
    return svg("".join(g), 470, 470, "Side view of the slot's lower end in shelf mode: slider on the stop, strip passing through, pin in hole A")

# ---------- 3. the ramp: four moments as the lid slides into shelf mode ----------
def edge_at(z, dz):
    """x of the runner's outer (left) side at height z when the lid is dz above shelf mode; None if absent."""
    zb, zt = SLIDER_Z[0] + dz, SLIDER_Z[1] + dz
    if zb <= z <= zt:
        return -R_HEAD + max(0.0, CHAMFER - (z - zb))
    if -474 + dz <= z < zb:
        return -R_NECK
    return None

def pin_tip(dz):
    if abs(dz) < 1e-6:
        return -TIP
    xs = [edge_at(PIN_Z + t * PIN_D / 2, dz) for t in [i / 10 - 1 for i in range(21)]]
    xs = [x for x in xs if x is not None]
    return min(xs) if xs else -TIP

def ramp_frame(dz, title, note):
    S, ox, zc = 7.0, 110, PIN_Z
    X = lambda x: ox + x * S
    Z = lambda z: 135 - (z - zc) * S
    g = []
    g.append(rect(X(-HEAD), Z(zc + 16), X(HEAD), Z(zc - 16), "slotchamber"))
    zb, zt = SLIDER_Z[0] + dz, SLIDER_Z[1] + dz
    # strip below the slider
    g.append(rect(X(-R_NECK), Z(max(zb, zc - 16)), X(R_NECK), Z(zc - 16), "runner"))
    top, bot = min(zt, zc + 16), max(zb, zc - 16)
    if top > bot:
        pts = [(X(-R_HEAD), Z(top)), (X(R_HEAD), Z(top)), (X(R_HEAD), Z(bot))]
        if zb >= zc - 16:
            pts += [(X(-R_HEAD + CHAMFER), Z(zb)), (X(-R_HEAD), Z(zb + CHAMFER))]
        else:
            pts += [(X(-R_HEAD), Z(bot))]
        g.append(poly(pts, "runner"))
        if abs(dz) < 1e-6:
            g.append(rect(X(-R_HEAD - 0.1), Z(PIN_Z + 2.7), X(-TIP + 0.4), Z(PIN_Z - 2.7), "hole"))
    tip = pin_tip(dz)
    g.append(rect(X(-14.5), Z(zc + 2.5), X(tip), Z(zc - 2.5), "pin"))
    g.append(line(X(-TIP), Z(zc + 14), X(-TIP), Z(zc - 14), "ref"))
    g.append(text(X(-TIP) + 3, Z(zc + 13), "locked", "lbl muted"))
    out = -TIP - tip
    body = "".join(g)
    return (f'<figure class="frame"><figcaption><b>{title}</b></figcaption>'
            f'{svg(body, 220, 270, title)}<p class="note">{note} Pin out <span class="num">{out:.2f}</span> mm.</p></figure>')

frames = "".join([
    ramp_frame(40, "1 · On the strip", "The spring presses the pin against the narrow strip."),
    ramp_frame(21.6, "2 · The ramp arrives", "The slider's sloped corner meets the pin and pushes it outward."),
    ramp_frame(8, "3 · On the head", "The pin slides along the side of the wide head."),
    ramp_frame(0, "4 · Locked", "The slider lands on the stop; hole A lines up and the pin snaps in."),
])

# ---------- 4. options for a full-length T ----------
def option(kind):
    S, ox = 2.2, 200
    X = lambda x: ox + x * S
    Z = lambda z: 20 + (-95 - z) * S
    g = [rect(X(-HEAD), Z(-95), X(HEAD), Z(FRAME_Z0), "slotchamber"),
         line(X(-MEMBER - 3), Z(FRAME_Z0), X(MEMBER + 3), Z(FRAME_Z0), "edge")]
    for sgn in (-1, 1):
        a, b = sorted((sgn * NECK, sgn * HEAD))
        g.append(rect(X(a), Z(STOP_Z[1]), X(b), Z(STOP_Z[0]), "fixed" if kind == "waist" else "ghost"))
    if kind == "waist":
        g.append(rect(X(-R_HEAD), Z(-105), X(R_HEAD), Z(-160), "runner"))
        g.append(rect(X(-R_NECK), Z(-160), X(R_NECK), Z(-180), "runner"))
        g.append(rect(X(-R_HEAD), Z(-180), X(R_HEAD), Z(-225), "runner"))
        g.append(text(X(MEMBER + 3), Z(-170), "narrow waist only where", "lbl"))
        g.append(text(X(MEMBER + 3), Z(-170) + 13, "it passes the stop", "lbl"))
        g.append(text(X(MEMBER + 3), Z(-205), "T-shaped below", "lbl"))
    else:
        g.append(rect(X(-R_HEAD), Z(-105), X(R_HEAD), Z(-225), "runner"))
        g.append(rect(X(-MEMBER - 6), Z(-150), X(-MEMBER), Z(-160), "fixed"))
        g.append(rect(X(-MEMBER - 6), Z(-118), X(-MEMBER - 0.5), Z(-128), "lidlug"))
        g.append(text(X(MEMBER + 3), Z(-140), "T-shaped full length;", "lbl"))
        g.append(text(X(MEMBER + 3), Z(-140) + 13, "the stop moves outside", "lbl"))
        g.append(text(X(-MEMBER - 7), Z(-163), "catch on the frame", "lbl", "end"))
        g.append(text(X(-MEMBER - 7), Z(-115), "lug on the lid rail", "lbl", "end"))
    return svg("".join(g), 420, 320, "Option sketch: " + ("a narrow waist only where the runner passes the stop" if kind == "waist" else "the stop moved outside the slot"))

html = open(__file__.replace("make.py", "template.html")).read()
for k, v in {"SEC_A": sec_a, "SEC_B": sec_b, "SEC_C": sec_c, "ELEV": elevation(), "FRAMES": frames,
             "OPT1": option("waist"), "OPT2": option("outside")}.items():
    html = html.replace("{{" + k + "}}", v)
open(__file__.replace("make.py", "index.html"), "w").write(html)
print("ok", len(html))
