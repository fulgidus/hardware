import sys, math
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from model import *
from cadquery.occ_impl.exporters.svg import getPaths
from cadquery.occ_impl.shapes import Shape, Compound, TOLERANCE
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepLib import BRepLib
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector

def norm(v): l=math.sqrt(sum(c*c for c in v)); return tuple(c/l for c in v)
def cross(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def dot(a,b): return sum(x*y for x,y in zip(a,b))

VIEWS = {
 "front": ((1,0,0),(0,1,0)),
 "side":  ((0,-1,0),(1,0,0)),
 "plan":  ((0,0,1),(0,1,0)),
}
def iso_dir(N):
    N=norm(N); Vx=norm(cross((0,0,1),N)); return (N,Vx)

def hlr(shape, N, Vx):
    algo=HLRBRep_Algo(); algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(),gp_Dir(*N),gp_Dir(*Vx))))
    algo.Update(); algo.Hide()
    h=HLRBRep_HLRToShape(algo)
    vis=[c for c in (h.VCompound(),h.Rg1LineVCompound(),h.OutLineVCompound()) if not c.IsNull()]
    hid=[c for c in (h.HCompound(),h.OutLineHCompound()) if not c.IsNull()]
    for e in vis+hid: BRepLib.BuildCurves3d_s(e,TOLERANCE)
    vis=[Shape(x) for x in vis]; hid=[Shape(x) for x in hid]
    hp,vp=getPaths(vis,hid)
    bb=Compound.makeCompound(vis+hid).BoundingBox()
    return vp,hp,bb

class View:
    def __init__(s, shape, N, Vx, cx, cy, scale, hidden=True):
        s.N=norm(N); s.Vx=norm(Vx); s.Vy=cross(s.N,s.Vx)
        s.vp,s.hp,s.bb=hlr(shape,s.N,s.Vx)
        s.scale=scale
        # centra il bbox su (cx,cy)
        mx=(s.bb.xmin+s.bb.xmax)/2; my=(s.bb.ymin+s.bb.ymax)/2
        s.ox=cx-mx*scale; s.oy=cy+my*scale
        s.hidden=hidden
    def p(s,P):
        u=dot(P,s.Vx); v=dot(P,s.Vy)
        return (s.ox+u*s.scale, s.oy-v*s.scale)
    def svg(s):
        sw=0.55/s.scale
        g=f'<g transform="translate({s.ox:.2f},{s.oy:.2f}) scale({s.scale},{-s.scale})" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        if s.hidden:
            g+=f'<g stroke="#666" stroke-width="{sw*0.8:.4f}" stroke-dasharray="{3/s.scale:.3f},{2/s.scale:.3f}">'+''.join(f'<path d="{p}"/>' for p in s.hp)+'</g>'
        g+=f'<g stroke="#000" stroke-width="{sw*1.6:.4f}">'+''.join(f'<path d="{p}"/>' for p in s.vp)+'</g></g>'
        return g

FONT='font-family="DejaVu Sans, Arial, sans-serif"'
def label(view, P, n, dx, dy):
    x,y=view.p(P); lx,ly=x+dx,y+dy
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.8" fill="#000"/>'
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{lx:.1f}" y2="{ly:.1f}" stroke="#000" stroke-width="0.6"/>'
            f'<text x="{lx+(3 if dx>=0 else -3):.1f}" y="{ly+4:.1f}" font-size="13" {FONT} text-anchor="{"start" if dx>=0 else "end"}">{n}</text>')

def dim(view, P1, P2, off, text, horizontal=True):
    (x1,y1),(x2,y2)=view.p(P1),view.p(P2)
    s=''
    if horizontal:
        yy=min(y1,y2)+off if off>0 else min(y1,y2)+off
        yy=(max(y1,y2)+off) if off>0 else (min(y1,y2)+off)
        s+=f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x1:.1f}" y2="{yy:.1f}" stroke="#444" stroke-width="0.4"/>'
        s+=f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{x2:.1f}" y2="{yy:.1f}" stroke="#444" stroke-width="0.4"/>'
        s+=f'<line x1="{x1:.1f}" y1="{yy:.1f}" x2="{x2:.1f}" y2="{yy:.1f}" stroke="#444" stroke-width="0.5" marker-start="url(#a)" marker-end="url(#a)"/>'
        s+=f'<text x="{(x1+x2)/2:.1f}" y="{yy-3:.1f}" font-size="11" {FONT} text-anchor="middle">{text}</text>'
    else:
        xx=(max(x1,x2)+off) if off>0 else (min(x1,x2)+off)
        s+=f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{xx:.1f}" y2="{y1:.1f}" stroke="#444" stroke-width="0.4"/>'
        s+=f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{xx:.1f}" y2="{y2:.1f}" stroke="#444" stroke-width="0.4"/>'
        s+=f'<line x1="{xx:.1f}" y1="{y1:.1f}" x2="{xx:.1f}" y2="{y2:.1f}" stroke="#444" stroke-width="0.5" marker-start="url(#a)" marker-end="url(#a)"/>'
        s+=f'<text x="{xx+4:.1f}" y="{(y1+y2)/2+4:.1f}" font-size="11" {FONT}>{text}</text>'
    return s

W,H=1400,990
def sheet(title, subtitle, body, legend, tav, quad=True):
    defs='<defs><marker id="a" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,2 L10,5 L0,8 z" fill="#444"/></marker></defs>'
    frame=(f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="none" stroke="#000" stroke-width="1.5"/>'+
           (f'<line x1="700" y1="20" x2="700" y2="{H-20}" stroke="#bbb" stroke-width="0.5" stroke-dasharray="6,4"/>'
           f'<line x1="20" y1="495" x2="{W-20}" y2="495" stroke="#bbb" stroke-width="0.5" stroke-dasharray="6,4"/>' if quad else ''))
    # cartiglio in basso a destra? -> in basso a sinistra sotto pianta per non coprire l'iso
    tb_x,tb_y,tb_w=W-430, H-20-(26+16*len(legend)+52), 410
    tb_h=H-20-tb_y
    tb=(f'<rect x="{tb_x}" y="{tb_y}" width="{tb_w}" height="{tb_h}" fill="#fff" stroke="#000" stroke-width="1"/>'
        f'<text x="{tb_x+10}" y="{tb_y+22}" font-size="15" font-weight="bold" {FONT}>{title}</text>'
        f'<text x="{tb_x+10}" y="{tb_y+40}" font-size="11" {FONT}>{subtitle}</text>'
        f'<line x1="{tb_x}" y1="{tb_y+50}" x2="{tb_x+tb_w}" y2="{tb_y+50}" stroke="#000" stroke-width="0.6"/>')
    for i,(n,t) in enumerate(legend):
        tb+=f'<text x="{tb_x+12}" y="{tb_y+68+16*i}" font-size="11.5" {FONT}><tspan font-weight="bold">{n}</tspan>  {t}</text>'
    tb+=f'<text x="{tb_x+tb_w-10}" y="{tb_y+22}" font-size="12" text-anchor="end" {FONT}>{tav}</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#fff"/>{defs}{frame}{body}{tb}</svg>'

def qlabel(x,y,t): return f'<text x="{x}" y="{y}" font-size="13" font-style="italic" {FONT}>{t}</text>'

# ---------------- assiemi ----------------
d=drum_assy()
drum_items=[d["drum"],d["plates"],d["screws"],d["cap"],d["bearings"],d["shaft"]]
drum_placed=[ [place(x) for x in it] if isinstance(it,list) else place(it) for it in drum_items]
robot_inner=[chassis(), wheel(1), wheel(-1), n20(1), n20(-1), weapon_motor(), belt(), battery(), rx(), esc_w(), switch()]+drum_placed
robot=to_compound(robot_inner+[lid()])
robot_open=to_compound([x for x in robot_inner if x is not robot_inner[2]]+[lid().translate((0,0,45))])

# ---------- TAV 1: robot, 3 viste + iso ----------
sc=3.3
F=View(robot,*VIEWS["front"],350,250,sc)
S=View(robot,*VIEWS["side"],1050,250,sc)
P=View(robot,*VIEWS["plan"],350,740,sc)
I=View(robot,*iso_dir((1.5,-1.0,0.95)),860,650,sc*0.9,hidden=False)
body=F.svg()+S.svg()+P.svg()+I.svg()
body+=qlabel(30,40,"Vista frontale")+qlabel(720,40,"Vista laterale (da sinistra)")+qlabel(30,515,"Pianta")+qlabel(720,515,"Assonometria isometrica")
# quote
body+=dim(S,(0,-48,0),(107.5,-48,0),40,"≈108")
body+=dim(F,(0,-48,0),(0,48,0),40,"96")
body+=dim(S,(107.5,-48,0),(107.5,-48,40),30,"40",horizontal=False)
body+=dim(S,(88,0,0),(88,0,20),-0.1+0,"",horizontal=False) if False else ""
body+=dim(P,(0,-48,0),(0,48,0),-45,"96")
body+=dim(P,(0,-48,0),(107.5,-48,0),-60,"≈108",horizontal=False) if False else ""
# numeri sull'iso
body+=label(I,(66,-30,30),1,-30,90)
body+=label(I,(35,0,36.5),2,-60,-50)
body+=label(I,(88,-10,33.5),3,40,-70)
body+=label(I,(94,0,-13.5+20-4),4,90,20)
body+=label(I,(22,-48,20),5,-80,10)
legend1=[(1,"Telaio, PA12 MJF o TPU, su ordinazione"),(2,"Coperchio con foro interruttore e LED"),(3,"Drum in titanio, Ø27, L 36"),(4,"Placche d'impatto Hardox/AR500, 3 mm"),(5,"Ruote Ø40 in TPU, sporgono sopra e sotto")]
open('../sketches/tav1.svg','w').write(sheet("Antweight drum — bozzetto v1","Assieme. Misure in mm, quote indicative. Proiezione europea.",body,legend1,"Tav. 1/3"))

# ---------- TAV 2: robot aperto ----------
sc2=5.2
I2=View(robot_open,*iso_dir((1.3,-1.0,1.5)),600,470,sc2,hidden=False)
body=I2.svg()+qlabel(30,40,"Assonometria isometrica, coperchio sollevato")
L=[((40,-35,20),1,-90,120),((30,10,81.5),2,-80,-40),((88,-8,33.5),3,90,-50),   ((22,-28,25),6,-150,10),((54,4,31.5),7,60,-120),((75,-17.5,26),8,90,70),((9,-8,26),9,-130,-50),
   ((23,4,23),10,-60,-150),((37,-22,30),11,-200,45),((8,-22,35),12,-150,-20)]
for P3,n,dx,dy in L: body+=label(I2,P3,n,dx,dy)
legend2=[(1,"Telaio"),(2,"Coperchio"),(3,"Gruppo drum (tav. 3)"),(6,"Motoriduttore N20 (x2)"),(7,"Motore brushless arma 1806"),(8,"Cinghia O-ring Ø2 su gola del drum"),(9,"LiPo 3S ~180 mAh"),(10,"Ricevitore + ESC trazione (Malenki Nano)"),(11,"ESC brushless arma (AM32)"),(12,"Interruttore / safety link + LED")]
open('../sketches/tav2.svg','w').write(sheet("Antweight drum — bozzetto v1","Disposizione interna. Ruota sinistra e coperchio rimossi per chiarezza.",body,legend2,"Tav. 2/3",quad=False))

# ---------- TAV 3: drum ----------
sc3=7.0
drum_c=to_compound(drum_items)
expl=[d["drum"], [p.translate((0,0,0)) for p in d["plates"]], d["cap"].translate((0,22,0)),
      d["bearings"][0].translate((0,-30,0)), d["bearings"][1].translate((0,30,0)), d["shaft"].translate((0,0,0)).translate((0,0,0))]
# esploso: placche spostate radialmente
pl=d["plates"]; sc_=d["screws"]
expl=[d["drum"], pl[0].translate((0,0,12)), pl[1].translate((0,0,-12)),
      [s.translate((-14,0,12)) for s in sc_[:2]], [s.translate((14,0,-12)) for s in sc_[2:]],
      d["cap"].translate((0,26,0)), d["bearings"][1].translate((0,18,0)), d["bearings"][0].translate((0,-14,0)), d["shaft"].translate((0,-38,0))]
drum_x=to_compound(expl)
F3=View(drum_c,*VIEWS["front"],350,250,sc3)
S3=View(drum_c,*VIEWS["side"],1050,250,sc3)
P3_=View(drum_c,*VIEWS["plan"],350,740,sc3)
I3=View(drum_x,*iso_dir((1.0,-1.1,0.8)),830,670,3.9,hidden=False)
body=F3.svg()+S3.svg()+P3_.svg()+I3.svg()
body+=qlabel(30,40,"Vista frontale")+qlabel(720,40,"Vista laterale")+qlabel(30,515,"Pianta")+qlabel(720,515,"Esploso isometrico")
body+=dim(F3,(0,-18,13.5),(0,18,13.5),-70,"36")
body+=dim(S3,(0,0,-13.5),(0,0,13.5),-130,"Ø27",horizontal=False)
body+=dim(S3,(0,0,-18),(0,0,18),110,"Ø36 punte",horizontal=False)
body+=dim(F3,(0,-26.5,0),(0,26.5,0),150,"asse Ø5 x 53")
ls=[((0,-10,13.5),3,-120,0),((1.5,8,12+17.5),4,-80,-30),((-14+0.6,4.5,12+13.2),16,-90,20),((0,26+18,6),15,40,-60),((0,18+13,5),14,70,-20),((0,-38-24,2.5),13,-60,40),((0,-14-15,5.5),14,-50,50)]
for P3a,n,dx,dy in ls: body+=label(I3,P3a,n,dx,dy)
legend3=[(3,"Corpo drum, titanio Gr.5, CNC (~41 g nel bozzetto)"),(4,"Placche d'impatto Hardox/AR500, 3 mm, laser (x2)"),(13,"Asse fisso Ø5 acciaio"),(14,"Cuscinetti 685ZZ 5x11x5 (x2)"),(15,"Tappo, titanio, chiude la cavità"),(16,"Viti M2.5 svasate (x4) in sede con scalino")]
open('../sketches/tav3.svg','w').write(sheet("Antweight drum — gruppo arma","Misure in mm. Placche in sede: il colpo lo regge lo scalino, non le viti.",body,legend3,"Tav. 3/3"))
print("ok")
