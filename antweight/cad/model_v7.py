# Bozzetto v7 — ruote Ø60, drum a gabbia con 4 impattori, 4S. x avanti, y sinistra, z su, suolo z=0. mm.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import cadquery as cq
from model_v2 import box, cyl_y, to_compound

def ring(r0, r1, y0, y1): return cyl_y(0, 0, r1, y0, y1).cut(cyl_y(0, 0, r0, y0-1, y1+1))
def rot(w, a): return w.rotate((0, 0, 0), (0, 1, 0), a)
def seg(p, q, r):
    v = cq.Vector(*q) - cq.Vector(*p)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, v.Length, cq.Vector(*p), v.normalized()))

# ====================== DRUM (frame locale: asse = y, origine al centro) ======================
R_TIP = 28.0            # punte: Ø56
R_SEAT0, R_SEAT1 = 19.5, 23.5
YC = 17.5               # quota assiale delle due coppie: A (0°/180°) a -17,5, B (90°/270°) a +17,5
IMP_T, IMP_W = 4.5, 7.0 # impattore: spessore tangenziale, larghezza assiale
R_IMP0 = 21.0
HUB_Y = 21.0            # facce esterne dei mozzi
PAIRS = (((0, 180), -YC), ((90, 270), YC))

def impactor(a, yc):
    # piastrina d'acciaio temprato: base nella sede (r 21..23,5), punta a r 28; faccia d'attacco piatta, smusso sul dorso
    p = box(R_IMP0, R_TIP, yc-IMP_W/2, yc+IMP_W/2, -IMP_T/2, IMP_T/2)
    p = p.cut(cq.Workplane("XZ").polyline([(R_TIP-3, -IMP_T/2-0.1), (R_TIP+0.1, -IMP_T/2-0.1), (R_TIP+0.1, 0.5)]).close()
              .extrude(-(IMP_W+2)).translate((0, yc-IMP_W/2-1, 0)))
    return rot(p, a)

def screw_imp(a, yc):
    # vite M2 radiale dall'interno della sede: regge la forza centrifuga (circa 1 kN a 42.800 giri)
    s = cq.Workplane("YZ").center(yc, 0).circle(0.95).extrude(R_IMP0+2.6-R_SEAT0).translate((R_SEAT0, 0, 0))
    h = cq.Workplane("YZ").center(yc, 0).circle(1.9).extrude(1.3).translate((R_SEAT0-1.3, 0, 0))
    return rot(s.union(h), a)

def seat(a, yc):
    s = box(R_SEAT0, R_SEAT1, yc-IMP_W/2-0.0, yc+IMP_W/2+0.0, -3.5, 3.5)
    s = s.cut(box(R_IMP0, R_SEAT1+1, yc-IMP_W, yc+IMP_W, -IMP_T/2-0.05, IMP_T/2+0.05))   # sede: le spalle reggono l'urto
    s = s.cut(cq.Workplane("YZ").center(yc, 0).circle(1.05).extrude(5).translate((R_SEAT0-1, 0, 0)))
    return rot(s, a)

def spider(s):
    """Crociera di una coppia: mozzo con sede cuscinetto + 2 razze a traliccio + 2 sedi."""
    yc = s*YC; y0, y1 = (yc-IMP_W/2, yc+IMP_W/2)
    # sede del cuscinetto MR106ZZ (6x10x3) + spalla interna
    hub = ring(5.0, 6.7, min(s*18.0, s*HUB_Y), max(s*18.0, s*HUB_Y)).union(ring(3.7, 6.7, min(s*17.0, s*18.0), max(s*17.0, s*18.0)))
    angs = (0, 180) if s < 0 else (90, 270)
    out = hub
    for a in angs:
        sp = box(6.3, R_SEAT0+0.2, y0, y1, -2.2, 2.2).cut(box(8.3, R_SEAT0-1.6, y0+1.3, y1-1.3, -4, 4))
        out = out.union(rot(sp, a)).union(seat(a, yc))
    return out

def frame():
    """Gabbia in titanio stampato (SLM), pezzo unico: 2 crociere uguali ruotate di 90° + 4 tiranti."""
    f = spider(-1).union(spider(1))
    def pt(a, r, y): return (r*math.cos(math.radians(a)), y, -r*math.sin(math.radians(a)))
    for aa in (0, 180):
        for ab in (90, 270):
            f = f.union(seg(pt(aa, 20.5, -YC+2.5), pt(ab, 20.5, YC-2.5), 1.0))
    # fori per i perni del trascinatore nella crociera B
    f = f.cut(cq.Workplane("XZ").pushPoints([(0, 7.0), (0, -7.0)]).circle(1.3).extrude(-4).translate((0, YC-IMP_W/2-0.5, 0)))
    return f

def bearing(ri, ro, y0, y1):
    w = y1-y0; t = (ro-ri)*0.28
    inner = ring(ri, ri+t, y0, y1); outer = ring(ro-t, ro, y0, y1)
    rb = (ro-ri)/2-t+0.15; rm = (ri+ro)/2
    ball = cq.Workplane("XY").add(cq.Solid.makeTorus(rm, min(rb, w/2-0.2), pnt=cq.Vector(0, (y0+y1)/2, 0), dir=cq.Vector(0, 1, 0)))
    return [inner, outer, ball]
def b106(s): return bearing(3.0, 5.0, -HUB_Y, -18.0) if s < 0 else bearing(3.0, 5.0, 18.0, HUB_Y)

ARM_IN, ARM_T = 22.0, 5.0
def stub(s=-1):
    """Perno cavo fisso in titanio, uguale sui due lati: Ø6 (foro Ø3,6 per i fili), testa Ø12 fuori dal braccio."""
    p = cyl_y(0, 0, 3.0, -(ARM_IN+ARM_T), -14.6).union(cyl_y(0, 0, 6.0, -(ARM_IN+ARM_T)-1.5, -(ARM_IN+ARM_T)))
    p = p.cut(cyl_y(0, 0, 1.8, -40, 0))
    p = p.cut(cq.Workplane("XZ").pushPoints([(4.5, 0), (-4.5, 0)]).circle(1.05).extrude(-2).translate((0, -(ARM_IN+ARM_T)-1.6, 0)))
    return p if s < 0 else p.mirror("XZ")

def stator_flange():
    """Flangia del motore (alluminio 7075), avvitata in testa al perno sinistro. Statore: 2 viti M3 a 12 mm (Quanum BE1806)."""
    f = cyl_y(0, 0, 9.0, -14.6, -13.2).union(cyl_y(0, 0, 4.2, -16.0, -14.6))
    f = f.cut(cyl_y(0, 0, 1.8, -17, -13)).cut(cyl_y(0, 0, 3.05, -17, -14.6))
    f = f.cut(cq.Workplane("XZ").pushPoints([(6, 0), (-6, 0)]).circle(1.6).extrude(-2).translate((0, -14.7, 0)))
    return f

# motore brushless 1806 (statore fisso alla flangia, campana che gira). Riferimento: Quanum BE1806 2700KV, 3-4S, 21 g
def motor_fixed():
    base = cyl_y(0, 0, 9.5, -13.2, -11.9).cut(cyl_y(0, 0, 1.8, -14, -11))
    stator = cyl_y(0, 0, 9.0, -11.9, -5.2).cut(cyl_y(0, 0, 3.6, -12.5, -5))
    tube = ring(3.0, 3.6, -11.9, 0.3)
    return base.union(stator).union(tube)
def motor_rotor():
    bell = ring(10.5, 11.5, -11.7, 2.8).union(cyl_y(0, 0, 11.5, 1.3, 2.8).cut(cyl_y(0, 0, 1.5, 1, 3)))
    mags = ring(9.3, 10.5, -11.2, -4.7)
    shaft = cyl_y(0, 0, 1.5, -12.6, 2.8)
    return bell.union(mags).union(shaft)
def driver():
    d = cyl_y(0, 0, 9.0, 2.8, 4.2)
    pins = cq.Workplane("XZ").pushPoints([(0, 7.0), (0, -7.0)]).circle(1.25).extrude(-(YC-IMP_W/2+2.5-4.2)).translate((0, 4.2, 0))
    return d.union(pins)

WIRE_PTS = [(0, -12.4, 4.2), (0, -14.0, 1.0), (0, -16, 0), (0, -27.5, 0), (0, -29.5, 0), (-6, -31.5, 0), (-30, -31.5, 0)]
def wires():
    out = None
    for dz, dx in ((0.5, 0), (-0.28, 0.45), (-0.28, -0.45)):
        pts = [(x+dx, y, z+dz) for x, y, z in WIRE_PTS]
        for p, q in zip(pts[:-1], pts[1:]):
            w = seg(p, q, 0.42)
            out = w if out is None else out.union(w)
    return out

def drum_parts():
    imps = [impactor(a, yc) for angs, yc in PAIRS for a in angs]
    scr = [screw_imp(a, yc) for angs, yc in PAIRS for a in angs]
    return dict(frame=frame(), impactors=imps, screws=scr, b106=b106(-1)+b106(1),
                stub_l=stub(-1), stub_r=stub(1), flange=stator_flange(),
                mfix=motor_fixed(), mrot=motor_rotor(), driver=driver(), wires=wires())

# ====================== ROBOT ======================
DX, DZ = 79.0, 30.0           # asse del drum
AX, AZ = 32.0, 30.0           # asse ruote Ø60
WR = 30.0
WY0, WY1 = 32.0, 42.0         # ruote fra i due fianchi della carenatura
CW = 44.0                     # semilarghezza esterna
XB = 45.0                     # fronte del corpo centrale
XP = 64.0                     # fronte delle carenature ruote
Z0, Z1 = 10.0, 50.0           # corpo: le ruote sporgono 10 mm sopra e sotto
T = 1.6
SKX = DX                      # traversa della T sotto l'asse del drum: pattini (cuscinetti MR63ZZ) a terra, sopra e sotto
def place(w): return w.translate((DX, 0, DZ))

def chassis():
    c = box(0, XB, -30.4-T, 30.4+T, Z0, Z1).edges("|Z").fillet(3)
    c = c.cut(box(T, XB-T, -30.4, 30.4, Z0+T, Z1+1))
    for s in (1, -1):
        # carenatura ruote: due fianchi + fondo/cielo aperti per far sporgere la ruota
        yi0, yi1 = (30.4, 32.0) if s > 0 else (-32.0, -30.4)
        yo0, yo1 = (42.4, CW) if s > 0 else (-CW, -42.4)
        c = c.union(box(0, XP, yi0, yi1, Z0, Z1)).union(box(0, XP, yo0, yo1, Z0, Z1).edges("|Z").fillet(0.7))
        c = c.union(box(0, T, min(yi0, yo0), max(yi1, yo1), Z0, Z1))                 # chiusura posteriore
        c = c.union(box(XP-T, XP, min(yi0, yo0), max(yi1, yo1), Z0, Z0+4)).union(box(XP-T, XP, min(yi0, yo0), max(yi1, yo1), Z1-4, Z1))
        # braccio a T: primario dal corpo all'asse, traversa verticale con i cuscinetti d'appoggio
        y0, y1 = (ARM_IN, ARM_IN+ARM_T) if s > 0 else (-ARM_IN-ARM_T, -ARM_IN)
        prim = cq.Workplane("XZ").polyline([(XB-2, 16), (XB-2, 44), (DX, 38), (DX, 22)]).close().extrude(-(y1-y0)).translate((0, y0, 0))
        boss = cyl_y(DX, DZ, 8.5, y0, y1)
        bar = box(SKX-3, SKX+3, y0, y1, 3, 57).union(cyl_y(SKX, 3.0, 3.0, y0, y1)).union(cyl_y(SKX, 57.0, 3.0, y0, y1))
        c = c.union(prim).union(boss).union(bar)
        # alleggerimento triangolare nel primario
        c = c.cut(cq.Workplane("XZ").polyline([(52, 24), (52, 36), (68, 33), (68, 27)]).close().extrude(-(y1-y0)-2).translate((0, y0-1, 0)))
    for s in (1, -1):   # finestre di alleggerimento nei fianchi interni (la ruota resta coperta da quello esterno)
        c = c.cut(box(6, 26, s*29 - 3, s*29 + 3 if s>0 else s*29+3, Z0+6, Z1-6).translate((0, 2*s, 0)))
        c = c.cut(box(48, XP-4, s*31.2-1.5, s*31.2+1.5, Z0+5, Z1-5))
    c = c.cut(cq.Workplane("XY").pushPoints([(24, -14), (24, 14)]).rect(14, 18).extrude(4).translate((0, 0, Z0-1)))
    c = c.cut(cyl_y(DX, DZ, 3.05, -40, 40))                                        # perni del drum
    c = c.cut(cyl_y(AX, AZ, 1.6, -45, 45))                                         # assi ruote
    c = c.cut(cyl_y(SKX, 3.0, 1.5, -40, 40)).cut(cyl_y(SKX, 57.0, 1.5, -40, 40))   # perni d'appoggio
    # canale fili nel braccio sinistro: dal perno cavo al corpo
    c = c.cut(box(XB-3, DX-6, -ARM_IN-ARM_T/2-1.2, -ARM_IN-ARM_T/2+1.2, DZ-1.2, DZ+1.2))
    return c

def lid():
    l = box(0, XB, -32.0, 32.0, Z1, Z1+1.2).edges("|Z").fillet(3)
    l = l.cut(cq.Workplane("XY").center(8, 26).rect(5, 4).extrude(4).translate((0, 0, Z1-1)))   # interruttore
    l = l.cut(cq.Workplane("XY").pushPoints([(4, 0), (XB-4, 20), (XB-4, -20)]).circle(1.1).extrude(4).translate((0, 0, Z1-1)))
    return l

def wheel(s):
    y0, y1 = (WY0, WY1) if s > 0 else (-WY1, -WY0)
    w = cyl_y(AX, AZ, WR, y0, y1).cut(cyl_y(AX, AZ, WR-4, y0-1, y1+1))         # battistrada in schiuma/gomma
    hub = cyl_y(AX, AZ, 5, y0, y1).cut(cyl_y(AX, AZ, 1.5, y0-1, y1+1))
    for k in range(5):
        a = math.radians(90+72*k)
        sp = box(-1.2, 1.2, y0+3, y1-3, 4.5, WR-3.6)
        w = w.union(sp.rotate((0, 0, 0), (0, 1, 0), 72*k).translate((AX, 0, AZ)))
    return w.union(hub)

def n20(s):
    # motoriduttore N20 12 V: riduttore verso la ruota, motore verso il centro
    yg0, yg1 = (21.4, 30.4) if s > 0 else (-30.4, -21.4)
    ym0, ym1 = (6.4, 21.4) if s > 0 else (-21.4, -6.4)
    g = box(AX-6, AX+6, yg0, yg1, AZ-5, AZ+5)
    m = cyl_y(AX, AZ, 6, ym0, ym1).intersect(box(AX-6, AX+6, -40, 40, AZ-5, AZ+5))
    sh = cyl_y(AX, AZ, 1.5, yg0, yg1+2) if s > 0 else cyl_y(AX, AZ, 1.5, yg0-2, yg1)
    return g.union(m).union(sh)

def battery(): return box(2.5, 14.5, -22.5, 22.5, 16.0, 44.0)   # LiPo 4S ~180 mAh, in piedi
def rx():      return box(16.5, 19.5, -12, 12, 14, 46)           # ricevitore + regolatori trazione
def esc_w():   return box(39.0, 43.0, -10, 10, 16, 44)           # regolatore motore arma 4S
def switch():  return box(5.5, 10.5, 24.0, 28.0, 38.0, Z1+1.5)
def skid(s, top):
    y0, y1 = (ARM_IN+ARM_T+0.2, ARM_IN+ARM_T+2.7) if s > 0 else (-ARM_IN-ARM_T-2.7, -ARM_IN-ARM_T-0.2)
    z = 57.0 if top else 3.0
    return cyl_y(SKX, z, 3.0, y0, y1).cut(cyl_y(SKX, z, 1.5, y0-1, y1+1))

def robot_parts():
    d = drum_parts()
    return d, dict(chassis=chassis(), lid=lid(), wheels=[wheel(1), wheel(-1)], n20=[n20(1), n20(-1)],
                   battery=battery(), rx=rx(), esc=esc_w(), switch=switch(),
                   skids=[skid(s, t) for s in (1, -1) for t in (False, True)])

# ====================== MASSE E INERZIA ======================
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
def vol(w):
    ws = w if isinstance(w, list) else [w]
    return sum(x.val().Volume() for x in ws)
def Iy(w, rho):   # rho in g/mm3 -> kg m2 attorno all'asse del drum (y locale), con Steiner
    ws = w if isinstance(w, list) else [w]; tot = 0
    for x in ws:
        g = GProp_GProps(); BRepGProp.VolumeProperties_s(x.val().wrapped, g)
        m = g.MatrixOfInertia(); c = g.CentreOfMass()
        tot += m.Value(2, 2) + g.Mass()*(c.X()**2 + c.Z()**2)
    return tot*rho*1e-3*1e-6

if __name__ == "__main__":
    d, r = robot_parts()
    TI, ST, AL, PA = 4.43e-3, 7.85e-3, 2.81e-3, 1.01e-3
    for k, rho in [("frame", TI), ("impactors", ST), ("screws", ST), ("b106", ST), ("stub_l", TI), ("stub_r", TI), ("flange", AL), ("driver", TI)]:
        print(k, round(vol(d[k])*rho, 2), "g", "I=%.3e" % Iy(d[k], rho))
    print("frame Al", round(vol(d["frame"])*AL, 2))
    print("chassis", round(vol(r["chassis"])*PA, 1), "lid", round(vol(r["lid"])*PA, 1))
    for k in ("chassis", "frame"):
        w = r[k] if k in r else d[k]
        print(k, "valid", w.val().isValid())
