import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import render_lib
from render_lib import View, VIEWS, iso_dir, label, dim, sheet, qlabel, FONT, cross, dot, norm
from drum_internals import *
from model_v2 import to_compound

P=parts()
# (chiave, numero, tratteggio)
SPEC=[("drum","3","ti"),("plates","4","st"),("screws","16","st"),("adapter","17","al"),("b6703","18","br"),
      ("mfix","7","mo"),("mrot","7","mo"),("mbear","7","br"),("driver","19","st"),("b685","14","br"),
      ("stub","15","st"),("shim","20","st"),("screw_r","21","st"),("arm_l","1","pa"),("arm_r","1","pa")]
def items(k): w=P[k]; return w if isinstance(w,list) else [w]
HALF=box(0,200,-200,200,-200,200)
cut_parts=[]; secfaces=[]
for k,n,h in SPEC:
    for w in items(k):
        c=w.cut(HALF)
        if c.val().isValid() and c.val().Volume()>1e-6:
            cut_parts.append(c)
            slab=w.intersect(box(-0.02,0,-200,200,-200,200))
            try:
                fs=[f for f in slab.faces().vals() if abs(f.normalAt().x-1)<1e-6 and abs(f.Center().x)<1e-3]
            except Exception: fs=[]
            for f in fs: secfaces.append((f,h))
comp=to_compound(cut_parts)
sc=8.6
S=View(comp,(1,0,0),(0,1,0),560,270,sc)

def face_path(view,f):
    d=''
    for wire in [f.outerWire()]+f.innerWires():
        n=max(16,int(wire.Length()/0.25))
        pts=[wire.positionAt(i/n) for i in range(n)]
        xy=[view.p((p.x,p.y,p.z)) for p in pts]
        d+='M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in xy)+' Z '
    return d
HATCH={"ti":("#000",45,3.2),"st":("#000",45,1.6),"al":("#000",-45,3.2),"br":("#000",-45,1.4),"mo":("#000",90,2.2),"pa":("#000",-45,5.0)}
defs=''.join(f'<pattern id="h_{k}" patternUnits="userSpaceOnUse" width="{sp}" height="{sp}" patternTransform="rotate({ang})"><line x1="0" y1="0" x2="0" y2="{sp}" stroke="{c}" stroke-width="0.45"/></pattern>' for k,(c,ang,sp) in HATCH.items())
body=f'<defs>{defs}</defs>'+S.svg()
for f,h in secfaces:
    body+=f'<path d="{face_path(S,f)}" fill="url(#h_{h})" fill-rule="evenodd" stroke="none"/>'
# asse
a1=S.p((0,-34,0)); a2=S.p((0,34,0))
body+=f'<line x1="{a1[0]:.1f}" y1="{a1[1]:.1f}" x2="{a2[0]:.1f}" y2="{a2[1]:.1f}" stroke="#444" stroke-width="0.6" stroke-dasharray="14,3,2,3"/>'
# percorso fili
route=[(0,-16.0,4.5),(0,-18.5,4.5),(0,-22,3.5),(0,-28.0,0.0)]
pts=[S.p(p) for p in route]
body+='<polyline points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'" fill="none" stroke="#000" stroke-width="2.2" stroke-linejoin="round"/>'
ex,ey=pts[-1]
body+=f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="6" fill="#fff" stroke="#000" stroke-width="1.2"/><line x1="{ex-4:.1f}" y1="{ey-4:.1f}" x2="{ex+4:.1f}" y2="{ey+4:.1f}" stroke="#000" stroke-width="1.2"/><line x1="{ex-4:.1f}" y1="{ey+4:.1f}" x2="{ex+4:.1f}" y2="{ey-4:.1f}" stroke="#000" stroke-width="1.2"/>'
body+=label(S,(0,-20,4.2),"22",-140,-150)
# etichette sezione
L=[((0,0,13.2),"3",40,-80),((0,-19.5,15.5),"4",-40,-60),((0,-30.5,-11),"17",-90,60),((0,-22.5,-10),"18",-60,110),
   ((0,-12,-9.6),"7",-20,140),((0,0,-6),"19",150,120),((0,22,-4.3),"14",40,120),((0,28,-3),"15",80,60),
   ((0,31.5,-2),"21",90,10),((0,24.9,3.5),"20",80,-70),((0,-27,11),"1",-110,-30),((0,27,7.5),"1",90,-60)]
for p,n,dx,dy in L: body+=label(S,p,n,dx,dy)
body+=dim(S,(0,-25,14),(0,25,14),-115,"50")
body+=dim(S,(0,-30.5,-13),(0,30.5,-13),95,"61 tra le facce esterne dei bracci")
body+=qlabel(30,40,"Sezione longitudinale sul piano dell'asse (metà posteriore)")
# esploso iso
ex_parts=[]
def mv(k,dy,dx=0,dz=0):
    for w in items(k): ex_parts.append(w.translate((dx,dy,dz)))
mv("arm_l",-60); mv("adapter",-44); mv("b6703",-30); mv("mfix",-18); mv("mbear",-18); mv("mrot",-4); mv("driver",8)
mv("drum",50); mv("b685",62); mv("shim",68); mv("stub",78); mv("screw_r",92); mv("arm_r",92)
I=View(to_compound(ex_parts),*iso_dir((1.0,-0.55,0.75)),470,775,2.55,hidden=False)
body+=I.svg()+qlabel(30,515,"Esploso isometrico, ordine di montaggio da sinistra")
lab=[((-20,-60+AL0+2.5,9),"1",-30,-60),((0,-44+AL0-2,12),"17",-20,-80),((0,-30-22.5,11.5),"18",-10,-90),((0,-18-16,9.5),"7",0,-100),
     ((0,8+0.7,9),"19",10,-100),((0,50,14),"3",30,-120),((0,62+24.4,5.5),"14",40,-90),((0,78+30,3.5),"15",50,-60),((0,92+31.5,2.75),"21",60,30)]
for p,n,dx,dy in lab: body+=label(I,p,n,dx,dy)
legend=[(1,"Bracci a T del telaio (PA12), 5 mm, canale fili 3x3 nel sinistro"),(3,"Guscio drum Ti Gr.5: sede 6703, diaframma, fondo con sede 685"),
        (4,"Placche Hardox/AR500 (3), 16 viti M2.5"),(7,"Motore 1806 a cassa rotante, albero accorciato col seeger"),
        (14,"685ZZ 5x11x5 nel fondo destro"),(15,"Perno fisso Ø5 acciaio, piantato nel braccio destro"),
        (17,"Adattatore statore Al 7075, flangia 3xM2, manicotto Ø17"),(18,"6703ZZ 17x23x4: regge il drum sul manicotto"),
        (19,"Trascinatore acciaio: 2 viti sulla campana, 2 perni nel diaframma"),(20,"Rasamento 0,5-1 mm"),(21,"Vite M3 di chiusura del perno"),
        (22,"Fili di fase: asola nel manicotto, foro radiale, canale nel braccio")]
open('../sketches/tav4.svg','w').write(sheet("Drum — interno del gruppo arma","Urti sui cuscinetti 6703 e 685, il motore trasmette solo coppia.",body,legend,"Tav. 4/4",quad=False))
print("ok")
