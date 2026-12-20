# Tavole del bozzetto v7. Uso: python3 render_v7.py <cartella di uscita>
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import math
import cadquery as cq
import render_lib
from render_lib import View, VIEWS, iso_dir, label, dim, sheet, qlabel, FONT, norm, cross
from model_v7 import *

OUT = sys.argv[1] if len(sys.argv) > 1 else '../sketches/v7'
os.makedirs(OUT, exist_ok=True)
d, r = robot_parts()
def L(x): return x if isinstance(x, list) else [x]
drum_keys = ["frame", "impactors", "screws", "b106", "stub_l", "stub_r", "flange", "mfix", "mrot", "driver"]
drum_local = [w for k in drum_keys for w in L(d[k])]
drum_placed = [place(w) for w in drum_local]
inner = [r["chassis"], *r["wheels"], *r["n20"], r["battery"], r["rx"], r["esc"], r["switch"], *r["skids"]] + drum_placed
robot = to_compound(inner + [r["lid"]])
robot_open = to_compound(inner)
LENGTH = DX + R_TIP

def overlay(V, shape, dash=True, sw=1.0):
    vp, hp, bb = render_lib.hlr(shape, V.N, V.Vx)
    da = f'stroke-dasharray="{4/V.scale:.3f},{2/V.scale:.3f}"' if dash else ''
    return (f'<g transform="translate({V.ox:.2f},{V.oy:.2f}) scale({V.scale},{-V.scale})" fill="none" stroke="#000" stroke-width="{sw/V.scale:.4f}" {da}>'
            + ''.join(f'<path d="{p}"/>' for p in vp+hp) + '</g>')

# ---------------- TAV 1: assieme ----------------
sc = 3.7
F = View(robot, *VIEWS["front"], 350, 255, sc)
S = View(robot, *VIEWS["side"], 1040, 255, sc)
P = View(robot, *VIEWS["plan"], 350, 735, sc)
I = View(robot, *iso_dir((1.5, -1.0, 0.95)), 830, 670, sc*0.8, hidden=False)
body = F.svg()+S.svg()+P.svg()+I.svg()
body += qlabel(30, 40, "Vista frontale")+qlabel(720, 40, "Vista laterale (da sinistra)")+qlabel(30, 515, "Pianta")+qlabel(720, 515, "Assonometria isometrica")
cx, cy = S.p((DX, 0, DZ))
body += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R_TIP*sc:.1f}" fill="none" stroke="#444" stroke-width="0.6" stroke-dasharray="10,3,2,3"/>'
body += dim(S, (0, -CW, 0), (LENGTH, -CW, 0), 95, f"{LENGTH:.0f} (inviluppo punte)".replace('.', ','))
body += dim(S, (LENGTH, -CW, 0), (LENGTH, -CW, 60), 30, "60", horizontal=False)
body += dim(F, (0, -CW, 0), (0, CW, 0), 38, f"{2*CW:.0f}")
body += dim(F, (0, CW, 0), (0, CW, 60), 30, "60", horizontal=False)
body += dim(F, (0, CW, Z0), (0, CW, Z1), 75, "corpo 40", horizontal=False)
body += dim(P, (0, -CW, 0), (0, CW, 0), -40, f"{2*CW:.0f}")
body += dim(P, (0, -CW, 0), (LENGTH, -CW, 0), -40, f"{LENGTH:.0f}", horizontal=False)
body += dim(P, (LENGTH-4, -21, 0), (LENGTH-4, 21, 0), 30, "drum 42")
# ---- suolo, appoggi e baricentro (nei due orientamenti) ----
MASSES = [(r["chassis"], 38.3), (r["wheels"], 14), (r["n20"], 19), (r["battery"], 22), (r["rx"], 3.5), (r["esc"], 5), (r["switch"], 2), (r["skids"], 2)]
Mt = Xt = Zt = 0
for w, m in MASSES:
    cc = cq.Compound.makeCompound([x.val() for x in L(w)]).Center(); Mt += m; Xt += m*cc.x; Zt += m*cc.z
for m, x, z in ((44, DX, DZ), (7, 40, 30)): Mt += m; Xt += m*x; Zt += m*z
CGX, CGZ = Xt/Mt, Zt/Mt
print("baricentro", round(CGX, 1), round(CGZ, 1))
def ground(V, a, b, z, txt, dashed=False):
    (x1, y1), (x2, y2) = V.p(a), V.p(b)
    o = f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#000" stroke-width="1.4" {"stroke-dasharray=\"8,4\"" if dashed else ""}/>'
    sgn = 1 if z == 0 else -1
    for k in range(int((x2-x1)/9)+1):
        xx = x1+k*9; o += f'<line x1="{xx:.1f}" y1="{y1:.1f}" x2="{xx-6:.1f}" y2="{y1+7*sgn:.1f}" stroke="#000" stroke-width="0.5"/>'
    o += f'<text x="{x2+6:.1f}" y="{y2+4:.1f}" font-size="10.5" {FONT}>{txt}</text>'
    return o
def support(V, P, up=True):
    x, y = V.p(P); s = 1 if up else -1
    return f'<path d="M{x:.1f},{y:.1f} L{x-6:.1f},{y+11*s:.1f} L{x+6:.1f},{y+11*s:.1f} Z" fill="#000"/>'
def cog(V, P):
    x, y = V.p(P); rr = 7
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr}" fill="#fff" stroke="#000" stroke-width="1.2"/>'
            f'<path d="M{x:.1f},{y-rr:.1f} A{rr},{rr} 0 0 1 {x+rr:.1f},{y:.1f} L{x:.1f},{y:.1f} Z" fill="#000"/>'
            f'<path d="M{x:.1f},{y+rr:.1f} A{rr},{rr} 0 0 1 {x-rr:.1f},{y:.1f} L{x:.1f},{y:.1f} Z" fill="#000"/>')
body += ground(S, (-8, 0, 0), (LENGTH+8, 0, 0), 0, "suolo")
body += ground(S, (-8, 0, 60), (LENGTH+8, 0, 60), 60, "suolo da capovolto", dashed=True)
for xx in (AX, SKX):
    body += support(S, (xx, -CW, 0), True) + support(S, (xx, -CW, 60), False)
body += cog(S, (CGX, -CW, CGZ))
body += dim(S, (AX, -CW, 0), (SKX, -CW, 0), 58, f"{SKX-AX:.0f} fra ruota e pattino".replace('.', ','))
body += dim(S, (AX, -CW, 60), (CGX, -CW, 60), -22, f"baricentro {CGX-AX:.0f} davanti all'asse ruote")
body += ground(F, (0, -CW-8, 0), (0, CW+8, 0), 0, "")
for yy in (-37, -29, 29, 37):
    body += support(F, (0, yy, 0), True)
for p, n, dx, dy in [((40, -CW, 30), 1, -60, 120), ((20, 0, Z1+1.2), 2, 90, -45), ((DX+20, 0, DZ+20), 3, 40, -110),
                     ((DX+R_TIP*0.7, -17.5, DZ+R_TIP*0.7), 4, 110, -40), ((AX+10, -37, 60), 5, -40, -80), ((SKX, -29, 3), 13, -60, 90)]:
    body += label(I, p, n, dx, dy)
legend1 = [(1, "Telaio in nylon PA12 (stampa MJF): corpo + carenature + bracci a T"), (2, "Coperchio"),
           (3, "Drum a gabbia in titanio, Ø56 alle punte, motore dentro"), (4, "4 impattori in acciaio temprato, a coppie opposte"),
           (5, "Ruote Ø60 dentro le carenature, sporgono 10 mm sopra e sotto"), (13, "Pattini: cuscinetti MR63ZZ sotto l'asse del drum (x4)"), ("▲", "Appoggi a terra: 2 ruote + 2 pattini, anche da capovolto")]
open(f'{OUT}/tav1.svg', 'w').write(sheet("Antweight drum — bozzetto v7", f"Ingombro {LENGTH:.0f} x {2*CW:.0f} x 60 mm (dima 150 x 150). Proiezione europea.", body, legend1, "Tav. 1/4"))
print("tav1")

# ---------------- TAV 2: interno ----------------
I2 = View(robot_open, *iso_dir((1.2, -1.0, 1.9)), 600, 470, 6.0, hidden=False)
body = I2.svg()+qlabel(30, 40, "Assonometria isometrica, coperchio rimosso")
for p, n, dx, dy in [((20, -CW, 15), 1, -90, 120), ((DX+10, 0, DZ+R_TIP-4), 3, 160, -10), ((AX, -40, 60), 5, -150, -30),
                     ((AX, 12, AZ+6), 6, -250, -250), ((8, 10, 44), 9, -60, -170), ((18, 6, 46), 10, 40, -190),
                     ((41, 0, 40), 11, 260, -60), ((8, 26, 52), 12, -140, -60), ((SKX, -29, 57), 13, -110, -70),
                     ((DX-10, -ARM_IN-ARM_T, 36), 14, -60, 190)]:
    body += label(I2, p, n, dx, dy)
legend2 = [(1, "Telaio"), (3, "Gruppo drum (tav. 3)"), (5, "Ruota Ø60, protetta dalla carenatura"), (6, "Motoriduttore N20 12 V, circa 600 giri/min (x2)"),
           (9, "Batteria LiPo 4S circa 180 mAh, in piedi dietro i motori"), (10, "Ricevitore con regolatori della trazione, in piedi"),
           (11, "Regolatore (ESC) del motore arma, 4S"), (12, "Interruttore / safety link + LED"),
           (13, "Pattini: cuscinetti MR63ZZ sotto l'asse del drum (x4)"), (14, "Braccio a T, canale fili nel braccio sinistro")]
open(f'{OUT}/tav2.svg', 'w').write(sheet("Antweight drum v7 — interno", "Coperchio rimosso. Ruote fuori dai bracci: il drum non le tocca.", body, legend2, "Tav. 2/4", quad=False))
print("tav2")

# ---------------- TAV 3: drum ----------------
drum_c = to_compound(drum_local + [d["wires"]])
sc3 = 6.2
F3 = View(drum_c, *VIEWS["front"], 350, 255, sc3)
S3 = View(drum_c, *VIEWS["side"], 1040, 255, sc3)
P3 = View(drum_c, *VIEWS["plan"], 350, 735, sc3)
def ex():
    o = []
    def mv(k, dy, dr=0):
        for w in L(d[k]): o.append(w.translate((0, dy, 0)))
    mv("stub_l", -42); mv("flange", -26); mv("mfix", -14); mv("mrot", -2); mv("driver", 8)
    mv("stub_r", 42)
    o.append(d["frame"].translate((0, 22, 0)))
    for i, (angs, yc) in enumerate(PAIRS):
        for a in angs:
            ca, sa = math.cos(math.radians(a)), -math.sin(math.radians(a))
            o.append(impactor(a, yc).translate((10*ca, 22, 10*sa)))
            o.append(screw_imp(a, yc).translate((-6*ca, 22, -6*sa)))
    return o
# cuscinetti: sinistro e destro spostati separatamente
def ex2():
    o = []
    bl = b106(-1); br = b106(1)
    for w in bl: o.append(w.translate((0, -34, 0)))
    for w in br: o.append(w.translate((0, 34, 0)))
    return o
EXC = to_compound(ex() + ex2())
I3 = View(EXC, *iso_dir((1.0, -1.1, 0.8)), 840, 680, 2.9, hidden=False)
body = F3.svg()+S3.svg()+P3.svg()+I3.svg()
body += qlabel(30, 40, "Vista frontale")+qlabel(720, 40, "Vista laterale: le 4 punte a 90°")+qlabel(30, 515, "Pianta")+qlabel(720, 515, "Esploso isometrico")
body += dim(F3, (0, -HUB_Y, R_TIP), (0, HUB_Y, R_TIP), -40, "42 fra i mozzi")
body += dim(F3, (0, -YC, -R_TIP), (0, YC, -R_TIP), 15, "35 fra le coppie")
body += dim(S3, (-R_TIP, 0, -R_TIP), (-R_TIP, 0, R_TIP), -30, "Ø56", horizontal=False)
body += dim(F3, (0, -27.5-1.5, 0), (0, 27.5+1.5, 0), 215, "58 fra le teste dei perni")
for p, n, dx, dy in [((0, 0, 20.5), 15, 60, -60), ((0, YC, R_TIP-1), 4, 60, -20), ((0, -24, 6), 17, -40, -60)]:
    body += label(F3, p, n, dx, dy)
for p, n, dx, dy in [((0, 0, R_TIP-1), 4, 80, -20), ((-R_TIP+1, 0, 0), 4, -60, -40), ((14, 0, 14), 15, 90, -40)]:
    body += label(S3, p, n, dx, dy)
# frecce di rotazione in vista laterale
cx, cy = S3.p((0, 0, 0)); rr = (R_TIP+5)*sc3
a0, a1 = math.radians(-30), math.radians(30)
body += (f'<path d="M{cx+rr*math.cos(a0):.1f},{cy-rr*math.sin(a0):.1f} A{rr:.1f},{rr:.1f} 0 0 0 {cx+rr*math.cos(a1):.1f},{cy-rr*math.sin(a1):.1f}" '
         f'fill="none" stroke="#000" stroke-width="1.2" marker-end="url(#a)"/>')
body += f'<text x="{cx+rr+12:.1f}" y="{cy+4:.1f}" font-size="11" {FONT}>verso di rotazione:</text><text x="{cx+rr+12:.1f}" y="{cy+18:.1f}" font-size="11" {FONT}>davanti sale</text>'
body += overlay(I3, d["wires"].translate((0, -42, 0)).val())
for p, n, dx, dy in [((0, -42-27.5, 5), 17, -50, -70), ((0, -26-13.2, 9), 18, -40, -90), ((0, -14-8, 9), 7, -10, -110),
                     ((0, 8+3.5, 9), 19, -20, -130), ((-20, 22-YC, -2), 15, -120, 60), ((0, 42+27.5, 5), 17, 60, 70),
                     ((0, -34-19.5, 5), 16, -60, 70), ((0, 34+19.5, 5), 16, 40, 80), ((0, 22+YC, -R_TIP-10), 4, 30, 90),
                     ((0, -42-30, 0), 22, -100, 40)]:
    body += label(I3, p, n, dx, dy)
legend3 = [(4, "Impattori acciaio temprato 4,5 x 7, 1,5 g l'uno, a 0°/180° e 90°/270°"), (15, "Gabbia in titanio stampato SLM: 2 crociere + 4 tiranti"),
           (16, "Cuscinetto a sfere MR106ZZ 6x10x3 mm (x2)"), (17, "Perno cavo fisso Ø6 in titanio, uguale sui due lati"),
           (18, "Flangia del motore, alluminio 7075"), (7, "Motore brushless 1806 circa 3000KV"),
           (19, "Trascinatore in titanio: disco + 2 perni"), (22, "Fili del motore dentro il perno cavo (tratteggio)")]
open(f'{OUT}/tav3.svg', 'w').write(sheet("Drum v7 — gabbia a 4 impattori", "Coppie opposte alla stessa quota: bilanciato da fermo e in rotazione.", body, legend3, "Tav. 3/4"))
print("tav3")
