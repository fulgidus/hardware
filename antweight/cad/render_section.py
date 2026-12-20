import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import render_lib
from render_lib import View, VIEWS, iso_dir, label, dim, sheet, qlabel, FONT, cross, dot, norm
from drum_internals import *
from model_v2 import to_compound

P=parts()
# (chiave, numero, tratteggio)
SPEC=[("drum","3","ti"),("plates","4","st"),("screws","16","st"),("adapter","17","al"),("b6703","18","br"),
      ("mfix","7","mo"),("mrot","7","mo"),("mbear","7","br"),("driver","19","st"),("adapter_r","17","al"),("b6703_r","18","br"),("arm_l","1","pa"),("arm_r","1","pa"),("wires","22","wi")]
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
sc=11.5
S=View(comp,(1,0,0),(0,1,0),520,430,sc)

def face_path(view,f):
    d=''
    for wire in [f.outerWire()]+f.innerWires():
        n=max(16,int(wire.Length()/0.25))
        pts=[wire.positionAt(i/n) for i in range(n)]
        xy=[view.p((p.x,p.y,p.z)) for p in pts]
        d+='M'+' L'.join(f'{x:.2f},{y:.2f}' for x,y in xy)+' Z '
    return d
HATCH={"ti":("#000",45,3.2),"st":("#000",45,1.6),"al":("#000",-45,3.2),"br":("#000",-45,1.4),"mo":("#000",90,2.2),"pa":("#000",-45,5.0),"wi":("#000",0,0.9)}
defs=''.join(f'<pattern id="h_{k}" patternUnits="userSpaceOnUse" width="{sp}" height="{sp}" patternTransform="rotate({ang})"><line x1="0" y1="0" x2="0" y2="{sp}" stroke="{c}" stroke-width="0.45"/></pattern>' for k,(c,ang,sp) in HATCH.items())
body=f'<defs>{defs}</defs>'+S.svg()
for f,h in secfaces:
    body+=f'<path d="{face_path(S,f)}" fill="url(#h_{h})" fill-rule="evenodd" stroke="none"/>'
# asse
a1=S.p((0,-34,0)); a2=S.p((0,34,0))
body+=f'<line x1="{a1[0]:.1f}" y1="{a1[1]:.1f}" x2="{a2[0]:.1f}" y2="{a2[1]:.1f}" stroke="#444" stroke-width="0.6" stroke-dasharray="14,3,2,3"/>'
ex,ey=S.p((0,-28,0))
body+=f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="6" fill="#fff" stroke="#000" stroke-width="1.2"/><line x1="{ex-4:.1f}" y1="{ey-4:.1f}" x2="{ex+4:.1f}" y2="{ey+4:.1f}" stroke="#000" stroke-width="1.2"/><line x1="{ex-4:.1f}" y1="{ey+4:.1f}" x2="{ex+4:.1f}" y2="{ey-4:.1f}" stroke="#000" stroke-width="1.2"/>'
tx,ty=S.p((0,-28,-6)); body+=f'<text x="{tx+40:.1f}" y="{ty+235:.1f}" font-size="10.5" {FONT}>⊗ i fili entrano nel canale del braccio, verso il corpo</text>'
# etichette sezione
L=[((0,0,13.2),"3",40,-80),((0,-19.5,15.5),"4",-40,-60),((0,-30.5,-11),"17",-90,60),((0,-22.5,-10),"18",-60,110),
   ((0,-12,-9.6),"7",-20,140),((0,0,-6),"19",150,120),((0,30.5,-11),"17",90,60),((0,22.5,-10),"18",60,110),((0,-27,11),"1",-110,-30),((0,27,11),"1",110,-30),
   ((0,-20,4.6),"22",-150,-170)]
for p,n,dx,dy in L: body+=label(S,p,n,dx,dy)
body+=dim(S,(0,-25,14),(0,25,14),-125,"50")
body+=dim(S,(0,-30.5,-13),(0,30.5,-13),120,"61 tra le facce esterne dei bracci")
body+=qlabel(30,40,"Sezione longitudinale sul piano dell'asse, metà posteriore. Scala circa 3:1")
legend=[(1,"Braccio a T (nylon PA12), 5 mm, uguale sui due lati"),(3,"Guscio del drum, titanio grado 5 fresato CNC"),
        (4,"Placche d'impatto, acciaio antiusura Hardox/AR500"),(7,"Motore brushless 1806 a cassa rotante"),(16,"Viti M2.5 a testa svasata"),
        (17,"Adattatore in alluminio 7075, uguale sui due lati"),(18,"Cuscinetto a sfere sottile 6703ZZ 17x23x4 mm (x2)"),
        (19,"Trascinatore in acciaio: disco + 2 perni"),(22,"Fili del motore: 3 fasi, verso il regolatore (ESC)")]
open('../sketches/tav4.svg','w').write(sheet("Drum — sezione del gruppo arma","Supporti simmetrici: urti sui due 6703, il motore trasmette solo coppia.",body,legend,"Tav. 4/6",quad=False))
print("ok")

P5=P
def ex_build(withplates=True):
    out=[]
    def mv(k,dy,dx=0,dz=0):
        for w in items(k): out.append(w.translate((dx,dy,dz)))
    mv("arm_l",-60); mv("adapter",-44); mv("b6703",-30); mv("mfix",-18); mv("mbear",-18); mv("mrot",-4); mv("driver",8)
    mv("drum",50); mv("plates",50,dz=0); mv("screws",50)
    mv("b6703_r",80); mv("adapter_r",94); mv("arm_r",110)
    # fili: tratto statore (con il motore) + tratto fisso (adattatore/braccio)
    pts=[(x,y-18,z) for x,y,z in WIRE_PTS[:2]]+[(x,y-44,z) for x,y,z in WIRE_PTS[2:4]]+[(x,y-60,z) for x,y,z in WIRE_PTS[4:]]
    return to_compound(out), wires(pts)
EX,WX=ex_build()
EXW=to_compound([*(ex_build.__defaults__ or ()), ]) if False else None
EXF=cq.Compound.makeCompound([EX, WX.val()])
A=View(EXF,*iso_dir((1.0,-0.55,0.75)),520,250,3.3,hidden=False)
B=View(EXF,(-1.0,-0.45,-0.8),cross((0,0,1),norm((-1.0,-0.45,-0.8))) if False else norm(cross((0,0,-1),norm((-1.0,-0.45,-0.8)))),520,720,3.3,hidden=False)
def overlay(V):
    vp,hp,bb=render_lib.hlr(WX.val(),V.N,V.Vx)
    sw=1.0/V.scale
    return (f'<g transform="translate({V.ox:.2f},{V.oy:.2f}) scale({V.scale},{-V.scale})" fill="none" stroke="#000" stroke-width="{sw:.4f}" stroke-dasharray="{4/V.scale:.3f},{2/V.scale:.3f}">'
            +''.join(f'<path d="{p}"/>' for p in vp+hp)+'</g>')
body=A.svg()+B.svg()+overlay(A)+overlay(B)
body+=qlabel(30,40,"Esploso A: da davanti, in alto a sinistra")+qlabel(30,495,"Esploso B: da dietro, in basso (lati nascosti in A)")
body+=f'<line x1="20" y1="480" x2="{1380}" y2="480" stroke="#bbb" stroke-width="0.5" stroke-dasharray="6,4"/>'
def lab2(V,ls):
    o=''
    for p,n,dx,dy in ls: o+=label(V,p,n,dx,dy)
    return o
LA=[((-20,-60+AL0+2.5,9),"1",-30,-70),((0,-44+AL0-2,12),"17",-20,-90),((0,-30-22.5,11.5),"18",-10,-100),((0,-18-16,9.5),"7",0,-110),
    ((0,8+0.7,9),"19",-40,-150),((0,50,14),"3",30,-110),((0,80+22.5,11.5),"18",40,-90),((0,94+30.5,12),"17",30,-90),((-20,110+28,9),"1",80,10),
    ((-46,-60-22,0),"22",-60,90),((-1.5,50-19.5,14+4),"4",-40,-80)]
body+=lab2(A,LA)
LB=[((0,-44+AL0-2,-12),"17",-40,80),((0,-30-20.5,-11.5),"18",-20,100),((0,-18-15.3,-9.3),"7",0,110),((0,8+1,-7),"19",10,110),
    ((0,50+25,-10),"3",30,110),((0,80+20.5,-11.5),"18",50,90),((0,94+30.5,-12),"17",60,60),((-46,-60-22,0),"22",-130,10),((0,50-19.5,-18),"4",-40,100)]
body+=lab2(B,LB)
open('../sketches/tav5.svg','w').write(sheet("Drum — esplosi da due angolazioni","Fili del motore a tratteggio spesso, anche dove passano dentro i pezzi.",body,legend,"Tav. 5/6",quad=False))
print("tav5 ok")
