# Bozzetto v3 — telaio corto e largo, drum incassato. x avanti, y sinistra, z su, suolo z=0. mm.
import cadquery as cq
from model_v2 import (box, cyl_y, drum_body, plates, screws, motor, stub_shaft, bearing_685,
                    PL, R_SH, L, to_compound)

DX, DZ = 60.0, 20.0          # asse drum
XF = 50.0                    # fronte dei fianchi (finiscono subito dopo le ruote)
SKX = 42.0                   # cuscinetti d'appoggio arretrati
CW = 40.0                    # semilarghezza
RW = 26.0                    # semilarghezza incasso drum (drum L=50 -> |y|<25)
T = 1.6                      # parete
AX = 24.0                    # asse ruote
WY0, WY1 = 28.5, 37.5        # ruote interne nei fianchi
def place(w): return w.translate((DX,0,DZ))

def _outline(x0,x1,cw,rw,xr,z0,z1):
    return box(x0,x1,-cw,cw,z0,z1).cut(box(xr,x1+10,-rw,rw,z0-1,z1+1))
def chassis():
    o = _outline(0,XF,CW,RW,DX-21,5,35).edges("|Z").fillet(4)
    i = _outline(T,XF-T,CW-T,RW+T,DX-21-T,5+T,36)
    c = o.cut(i)
    for s in (1,-1):   # finestre ruote nel fondo
        y0,y1 = (WY0-1,WY1+1) if s>0 else (-WY1-1,-WY0+1)
        c = c.cut(box(AX-21,AX+21,y0,y1,4,8))
    c = c.cut(cyl_y(AX,20,1.6,-41,41))                     # assi ruote
    # bracci sottili del drum: lamina 3 mm, portano solo statore/perno e i fili
    for s in (1,-1):
        y0,y1 = (25.5,28.5) if s>0 else (-28.5,-25.5)
        arm = (cq.Workplane("XZ").polyline([(DX-21,7),(DX-21,33),(DX,28),(DX,12)]).close().extrude(-(y1-y0)).translate((0,y0,0))
               .union(cyl_y(DX,DZ,8,y0,y1)))
        c = c.union(arm)
    c = c.cut(cyl_y(DX,DZ,2.6,-41,41))
    # canale fili nel braccio sinistro (verso lo statore del motore)
    c = c.cut(cq.Workplane("YZ").center(-27,20).rect(1.6,4).extrude(DX-(DX-21)).translate((DX-21-1,0,0)))
    # orecchie per i cuscinetti d'appoggio, arretrati sui fianchi esterni
    for s in (1,-1):
        y0,y1 = (CW-T,CW) if s>0 else (-CW,-CW+T)
        lug = box(SKX-6,SKX+6,y0,y1,0.5,39.5).union(cyl_y(SKX,5.5,6,y0,y1)).union(cyl_y(SKX,34.5,6,y0,y1))
        c = c.union(lug)
    return c
def lid():
    l = _outline(0,XF,CW,RW,DX-21,35,36.5).edges("|Z").fillet(4)
    for s in (1,-1):
        y0,y1 = (WY0-1,WY1+1) if s>0 else (-WY1-1,-WY0+1)
        l = l.cut(box(AX-21,AX+21,y0,y1,34,38))
    l = l.cut(cq.Workplane("XY").center(8,-14).rect(4,8).extrude(5).translate((0,0,34)))
    l = l.cut(cq.Workplane("XY").center(8,14).circle(1.6).extrude(5).translate((0,0,34)))
    return l
def wheel(s):
    y0,y1 = (WY0,WY1) if s>0 else (-WY1,-WY0)
    return cyl_y(AX,20,20,y0,y1).cut(cyl_y(AX,20,1.5,y0-1,y1+1))
def n20(s):
    yg0,yg1 = (16,26) if s>0 else (-26,-16)
    ym0,ym1 = (2,16) if s>0 else (-16,-2)
    return box(AX-6,AX+6,yg0,yg1,15,25).union(cyl_y(AX,20,6,ym0,ym1).intersect(box(AX-5,AX+5,-40,40,15,25)))
def battery():  return box(2.5, 15.5, -17, 17, 8, 27)        # 3S verticale tra piastra posteriore e motori
def rx():       return box(31, 34, -12, 12, 8, 32)           # ricevitore + ESC trazione, verticale
def esc_w():    return box(34.5, 37, -12, 4, 10, 30)         # ESC arma, verticale
def switch():   return box(5, 11, -16, -12, 28, 35)
def skid(s, top):
    y0,y1 = (CW,CW+5) if s>0 else (-CW-5,-CW)
    z = 34.5 if top else 5.5
    return cyl_y(SKX,z,5.5,y0,y1).cut(cyl_y(SKX,z,2.5,y0-1,y1+1))
def drum_parts():
    return {"drum":drum_body(),"plates":plates(),"screws":screws(),"motor":motor(),"bearing":bearing_685(),"shaft":stub_shaft()}

if __name__=="__main__":
    ch=chassis().val().Volume()*1.01e-3; l=lid().val().Volume()*1.01e-3
    print(dict(chassis=round(ch,1), lid=round(l,1)))
