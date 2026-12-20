# Bozzetto v7b — telaio a nervature + scocca a pannelli sostituibili, ruote nylon + TPU.
# x avanti, y sinistra, z su, suolo z=0. mm. Il drum è quello del v7 (model_v7.py).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import cadquery as cq
from model_v2 import box, cyl_y, to_compound
import model_v7 as v7
from model_v7 import (ring, seg, drum_parts, DX, DZ, R_TIP, ARM_IN, ARM_T, vol, Iy)

# ---------------- densità (g/mm3) e fonti ----------------
RHO = {
    "PA12": (1.01e-3, "HP PA12 MJF, scheda Proto3000 (ASTM D792)"),
    "TPU":  (1.22e-3, "TPU 95A, scheda Ultimaker (peso specifico 1,22)"),
    "Ti":   (4.43e-3, "Ti-6Al-4V grado 5, AZoM 4,43-4,51"),
    "Al":   (2.81e-3, "Al 7075, valore di riferimento 2,81"),
    "St":   (7.85e-3, "acciaio al carbonio / 12.9 / 52100, 7,85"),
}

AX, AZ, WR = 33.0, 30.0, 30.0           # asse ruote Ø60
WY0, WY1 = 32.0, 42.0                   # ruote
GY0 = 42.6                              # faccia interna delle protezioni ruota
Z0, Z1 = 12.0, 48.0                     # corpo alto 36: ruote e pattini sporgono 12 mm
XR = 46.0                               # fine del corpo, inizio dei bracci
SKX = DX
RAIL0, RAIL1 = ARM_IN, ARM_IN+ARM_T     # longheroni |y| 22..27 (proseguono nei bracci a T)

def M(w, s):  # specchia sul piano XZ per il lato destro
    return w if s > 0 else w.mirror("XZ")

# ================= TELAIO (nylon PA12 MJF, un pezzo) =================
def rail(s=1):
    """Longherone: sezione a doppia T nel corpo (ali 5 mm, anima 1,5), pieno nel braccio e attorno al riduttore."""
    y0, y1 = RAIL0, RAIL1; ym = (y0+y1)/2
    r = box(0, XR, y0, y1, Z0, Z0+1.8).union(box(0, XR, y0, y1, Z1-1.8, Z1))   # ali 1,8
    r = r.union(box(0, XR, ym-0.6, ym+0.6, Z0, Z1))                           # anima 1,2
    for x0 in (0, 17.5, 44):                                                   # irrigidimenti alle nervature
        r = r.union(box(x0, x0+1.5, y0, y1, Z0, Z1))
    # culla del riduttore N20 (12 x 10): spessore pieno 5 mm, parete 2 attorno
    r = r.union(box(AX-8, AX+8, y0, y1, AZ-7, AZ+7))
    r = r.cut(box(AX-6.05, AX+6.05, y0-1, y1+1, AZ-5.05, AZ+5.05))
    # diagonali dell'anima (traliccio) fra le ali e la culla
    for p, q in (((2, Z0+2), (AX-8, AZ-7)), ((2, Z1-2), (AX-8, AZ+7)), ((44, Z0+2), (AX+8, AZ-7)), ((44, Z1-2), (AX+8, AZ+7))):
        r = r.union(seg((p[0], ym, p[1]), (q[0], ym, q[1]), 1.6).intersect(box(0, XR, y0, y1, Z0, Z1)))
    # braccio: rastremato verso l'asse del drum, pieno 5 mm, con finestra
    arm = cq.Workplane("XZ").polyline([(XR-2, Z0+4), (XR-2, Z1-4), (DX, 38), (DX, 22)]).close().extrude(-(y1-y0)).translate((0, y0, 0))
    arm = arm.cut(cq.Workplane("XZ").polyline([(51, 23), (51, 37), (70, 34), (70, 26)]).close().extrude(-(y1-y0)-2).translate((0, y0-1, 0)))
    # tasche sui due lati del braccio: resta un'anima da 1,5 mm con bordo da 2,5
    pk = cq.Workplane("XZ").polyline([(XR+1, Z0+7), (XR+1, Z1-7), (DX-9.5, 35.2), (DX-9.5, 24.8)]).close()
    arm = arm.cut(pk.extrude(-(ym-0.75-y0+1)).translate((0, y0-1, 0)))
    arm = arm.cut(cq.Workplane("XZ").polyline([(XR+1, Z0+7), (XR+1, Z1-7), (DX-9.5, 35.2), (DX-9.5, 24.8)]).close().extrude(-(y1-ym-0.75+1)).translate((0, ym+0.75, 0)))
    boss = cyl_y(DX, DZ, 8.5, y0, y1)
    bar = box(SKX-3, SKX+3, y0, y1, 3, 57).union(cyl_y(SKX, 3.0, 3.0, y0, y1)).union(cyl_y(SKX, 57.0, 3.0, y0, y1))
    bar = bar.cut(box(SKX-1.5, SKX+1.5, y0-1, y1+1, 10, 21)).cut(box(SKX-1.5, SKX+1.5, y0-1, y1+1, 39, 50))   # alleggerimento traversa
    r = r.union(arm).union(boss).union(bar)
    # forature: perno drum Ø6, perni pattini Ø3, passaggio albero ruota
    r = r.cut(cyl_y(DX, DZ, 3.05, 0, 40)).cut(cyl_y(SKX, 3, 1.5, 0, 40)).cut(cyl_y(SKX, 57, 1.5, 0, 40))
    # canale dei fili (solo lato sinistro, ma lo lasciamo su entrambi: pezzi uguali)
    r = r.cut(box(XR-4, DX-6, ym-1.2, ym+1.2, DZ-1.2, DZ+1.2))
    return M(r, s)

def outriggers(s=1):
    """Mensole che reggono le protezioni ruota: 2 dietro (x 0-3) e 2 davanti (x 64-67), sopra e sotto."""
    o = None
    for x0 in (0.0, 64.0):
        for z0 in (Z0, Z1-4):
            b = box(x0, x0+3, RAIL1, GY0, z0, z0+4)
            o = b if o is None else o.union(b)
    # nella zona dei bracci le mensole anteriori partono dal braccio (x 64: braccio pieno fra z ~24 e ~36) -> montante
    o = o.union(box(64, 67, RAIL1, RAIL1+2.5, Z0, Z1).cut(box(63, 68, RAIL1-1, RAIL1+3.5, Z0+4, Z1-4)))
    o = o.union(box(64, 67, RAIL1, RAIL1+2.5, Z0, Z1).intersect(box(64, 67, RAIL1, RAIL1+2.5, Z0, Z1)))
    return M(o, s)

def rib(x0, window=True):
    """Nervatura trasversale: cornice 3 mm, anima 1,2, finestra di alleggerimento."""
    r = box(x0, x0+2, -RAIL0, RAIL0, Z0, Z1)
    if window:
        r = r.cut(box(x0-1, x0+3, -RAIL0+3, RAIL0-3, Z0+3, Z1-3))
        r = r.union(box(x0+0.4, x0+1.6, -RAIL0, RAIL0, Z0, Z1).cut(box(x0, x0+2, -RAIL0+3, RAIL0-3, Z0+3, Z1-3)))
    return r

def frame():
    f = rail(1).union(rail(-1)).union(outriggers(1)).union(outriggers(-1))
    f = f.union(rib(0)).union(rib(17.5)).union(rib(44))
    # passaggio fili arma nella nervatura anteriore
    f = f.cut(box(43, 47, -RAIL0-1, -RAIL0+2, DZ-1.5, DZ+1.5))
    # fori M2 per i pannelli (filetti nel nylon, Ø1,6)
    pts_tb = [(1, 15), (1, -15), (24.5, 24.5), (24.5, -24.5), (45, 15), (45, -15)]
    f = f.cut(cq.Workplane("XY").pushPoints(pts_tb).circle(0.8).extrude(6).translate((0, 0, Z1-5)))
    f = f.cut(cq.Workplane("XY").pushPoints(pts_tb).circle(0.8).extrude(6).translate((0, 0, Z0-1)))
    return f

# ================= SCOCCA (pannelli sostituibili, avvitati M2) =================
def top_panel():
    p = box(0, XR, -RAIL1, RAIL1, Z1, Z1+0.8).edges("|Z").fillet(2)
    p = p.cut(cq.Workplane("XY").pushPoints([(1.5, 15), (1.5, -15), (24.5, 24.5), (24.5, -24.5), (44.5, 15), (44.5, -15)]).circle(1.1).extrude(3).translate((0, 0, Z1-1)))
    p = p.cut(cq.Workplane("XY").center(7, 19).rect(5, 4).extrude(3).translate((0, 0, Z1-1)))         # interruttore
    p = p.union(box(3, XR-3, -0.6, 0.6, Z1+0.8, Z1+2.0)).union(box(20, 22, -RAIL1+3, RAIL1-3, Z1+0.8, Z1+2.0))  # costole
    return p
def bottom_panel():
    p = box(0, XR, -RAIL1, RAIL1, Z0-0.8, Z0).edges("|Z").fillet(2)
    p = p.cut(cq.Workplane("XY").pushPoints([(1.5, 15), (1.5, -15), (24.5, 24.5), (24.5, -24.5), (44.5, 15), (44.5, -15)]).circle(1.1).extrude(3).translate((0, 0, Z0-2)))
    p = p.union(box(3, XR-3, -0.6, 0.6, Z0-2.0, Z0-0.8)).union(box(20, 22, -RAIL1+3, RAIL1-3, Z0-2.0, Z0-0.8))
    return p
def rear_panel():
    """Paraurti posteriore: 1,2 mm al centro, 2,4 mm agli spigoli (spessore variabile)."""
    p = box(-1.2, 0, -GY0-1.2, GY0+1.2, Z0, Z1)
    for s in (1, -1):
        p = p.union(box(-2.4, 0, (GY0-6) if s > 0 else (-GY0-1.2), (GY0+1.2) if s > 0 else (-GY0+6), Z0, Z1))
    for yc in (-30, -17, 17, 30):                # finestre: resta una griglia a montanti
        p = p.cut(box(-4, 1, yc-4.5, yc+4.5, Z0+5, Z1-5))
    return p
def guard(s=1):
    """Protezione ruota: 1,6 mm nella metà anteriore (esposta), 1,0 mm in quella posteriore, smusso davanti."""
    g = box(0, 67, GY0, GY0+1.0, Z0, Z1).union(box(30, 67, GY0, GY0+1.6, Z0, Z1))
    g = g.cut(cq.Workplane("XY").polyline([(64, GY0+3), (68, GY0+3), (68, GY0-1)]).close().extrude(Z1-Z0+2).translate((0, 0, Z0-1)))
    g = g.cut(cq.Workplane("YZ").pushPoints([(GY0+1, 0)]).rect(1, 1).extrude(1))  # (nessun effetto: segnaposto)
    g = g.cut(cyl_y(AX, AZ, 2.0, GY0-1, GY0+3))       # foro d'ispezione mozzo
    for x0, x1 in ((4, 15), (17, 28)):                # metà posteriore a traliccio (lato meno esposto)
        g = g.cut(box(x0, x1, GY0-1, GY0+3, Z0+4, Z1-4))
    for x in (1.5, 65.5):
        for z in (Z0+2, Z1-2):
            g = g.cut(cq.Workplane("YZ").center(0, z).circle(1.1).extrude(1).translate((x, 0, 0)).rotate((x, 0, z), (x, 0, z+1), 0) if False else
                      cq.Workplane("XZ").center(x, z).circle(1.1).extrude(-4).translate((0, GY0-1, 0)))
    return M(g, s)

# ================= RUOTE: mozzo nylon PA12 + pneumatico TPU =================
def wheel_hub(s=1):
    y0, y1 = WY0, WY1
    rim = ring(27.8, 28.8, y0, y1).union(ring(27.0, 28.8, y0, y0+0.8)).union(ring(27.0, 28.8, y1-0.8, y1))   # cerchio 1,2 + bordini
    web = ring(4.0, 27.9, y0+4.5, y0+5.5)                                               # disco 1,2 mm
    for k in range(5):     # 5 finestre nel disco: restano 5 razze
        a = math.radians(72*k)
        web = web.cut(cyl_y(16.0*math.cos(a), -16.0*math.sin(a), 9.0, y0, y1))
    boss = ring(1.5, 4.0, y0+2, y1-2)
    h = rim.union(web).union(boss).cut(box(-0.6, 0.6, y0-1, y1+1, -2.0, -1.0))   # piano per l'albero a D
    return M(h.translate((AX, 0, AZ)), s)
def tyre(s=1):
    return M(ring(28.8, 30.0, WY0, WY1).translate((AX, 0, AZ)), s)   # pneumatico TPU 1,2 mm

# ================= COMPONENTI COMPRATI (ingombri) =================
def n20(s):
    g = box(AX-6, AX+6, 21.4, 30.4, AZ-5, AZ+5)
    m = cyl_y(AX, AZ, 6, 6.4, 21.4).intersect(box(AX-6, AX+6, -40, 40, AZ-5, AZ+5))
    sh = cyl_y(AX, AZ, 1.5, 30.4, WY1-1)
    return M(g.union(m).union(sh), s)
def battery(): return box(2.0, 17.0, -15.5, 15.5, 16.0, 43.0)     # Palm Power 4S 180 mAh: 31 x 15 x 27
def rx():      return box(20.0, 23.0, -12, 12, 14, 46)             # Malenki-HV (ingombro indicativo)
def esc_w():   return box(39.5, 43.5, -9, 9, 24, 36)              # Repeat Micro AM32: 18 x 12 x 4
def switch():  return box(4.5, 9.5, 17.0, 21.0, 38.0, Z1+1.0)
def skid(s, top):
    z = 57.0 if top else 3.0
    b = ring(1.5, 3.0, RAIL1+0.2, RAIL1+2.7).translate((SKX, 0, z))
    return M(b, s)
def screws_panels():
    """Viti M2 x 5 a testa cilindrica dei pannelli: 6 sopra, 6 sotto, 8 protezioni, 0 dietro (incastro + 2 viti)."""
    out = []
    pts = [(1.5, 15), (1.5, -15), (24.5, 24.5), (24.5, -24.5), (44.5, 15), (44.5, -15)]
    for x, y in pts:
        out.append(cq.Workplane("XY").center(x, y).circle(1.0).extrude(5).translate((0, 0, Z1-4)).union(
                   cq.Workplane("XY").center(x, y).circle(1.9).extrude(1.6).translate((0, 0, Z1+1))))
        out.append(cq.Workplane("XY").center(x, y).circle(1.0).extrude(5).translate((0, 0, Z0-1)).union(
                   cq.Workplane("XY").center(x, y).circle(1.9).extrude(1.6).translate((0, 0, Z0-2.6))))
    for s in (1, -1):
        for x in (1.5, 65.5):
            for z in (Z0+2, Z1-2):
                out.append(M(cyl_y(x, z, 1.0, GY0-4, GY0+1.0).union(cyl_y(x, z, 1.9, GY0+1.0 if x < 30 else GY0+1.6, (GY0+1.0 if x < 30 else GY0+1.6)+1.6)), s))
    return out

def parts():
    d = drum_parts()
    r = dict(frame=frame(), top=top_panel(), bottom=bottom_panel(), rear=rear_panel(), guards=[guard(1), guard(-1)],
             hubs=[wheel_hub(1), wheel_hub(-1)], tyres=[tyre(1), tyre(-1)], n20=[n20(1), n20(-1)],
             battery=battery(), rx=rx(), esc=esc_w(), switch=switch(),
             skids=[skid(s, t) for s in (1, -1) for t in (False, True)], screws=screws_panels())
    return d, r

if __name__ == "__main__":
    d, r = parts()
    for k, mat in (("frame", "PA12"), ("top", "PA12"), ("bottom", "PA12"), ("rear", "PA12"), ("guards", "PA12"),
                   ("hubs", "PA12"), ("tyres", "TPU"), ("screws", "Ti"), ("skids", "St")):
        V = vol(r[k]); print(f"{k:8s} {V/1000:7.3f} cm3  {V*RHO[mat][0]:6.2f} g")
    print("frame valid", r["frame"].val().isValid())
