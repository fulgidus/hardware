# Bozzetto antweight drum — geometria concettuale (mm). x avanti, y sinistra, z su. Suolo z=0.
import cadquery as cq
from math import pi

def box(x0,x1,y0,y1,z0,z1):
    return cq.Workplane("XY").box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))

def cyl_y(x,z,r,y0,y1):
    return cq.Workplane("XZ").circle(r).extrude(-(y1-y0)).translate((x,y0,z)) .translate((0,0,0))

# ---------- DRUM (frame locale: asse = y, centro in origine) ----------
R, L = 13.5, 36.0          # raggio corpo, lunghezza
Y0, Y1 = -L/2, L/2
PL = ((0, 1.0, 15.0), (180, -12.5, 1.0))
def drum_body():
    b = cyl_y(0,0,R,Y0,Y1)
    # cavità interna aperta sul lato +y (chiusa dal tappo)
    b = b.cut(cyl_y(0,0,10.2,Y0+4,Y1))
    # sede cuscinetto 685 sul fondo (Ø11 x 5) + passaggio asse
    b = b.cut(cyl_y(0,0,2.75,Y0-1,Y0+4.1))
    b = b.cut(cyl_y(0,0,5.5,Y0+4-0.01,Y0+4+0.01)) 
    # gola per cinghia O-ring (lato -y)
    g = cyl_y(0,0,R+1,Y0+1,Y0+4).cut(cyl_y(0,0,R-1.5,Y0,Y0+5))
    b = b.cut(g)
    # due sedi per placche, sfalsate, a 180°
    for ang, ya, yb in PL:
        p = box(-9, 3, ya, yb, 11.5, R+2)
        holes = (cq.Workplane("YZ").pushPoints([((ya+yb)/2-3.5, 13.2), ((ya+yb)/2+3.5, 13.2)])
                 .circle(1.25).extrude(6).translate((3,0,0)))
        cut = p.union(holes).rotate((0,0,0),(0,1,0),ang)
        b = b.cut(cut)
    return b

def plates():
    out = []
    for ang, ya, yb in PL:
        p = box(0, 3, ya+0.3, yb-0.3, 11.6, R+4.5)
        h = (cq.Workplane("YZ").pushPoints([((ya+yb)/2-3.5, 13.2), ((ya+yb)/2+3.5, 13.2)])
             .circle(1.35).extrude(3.2).translate((-0.1,0,0)))
        # svasatura viti sul lato d'attacco
        cs = (cq.Workplane("YZ").pushPoints([((ya+yb)/2-3.5, 13.2), ((ya+yb)/2+3.5, 13.2)])
              .circle(2.6).extrude(1.2).translate((-0.1,0,0)))
        p = p.cut(h).cut(cs)
        out.append(p.rotate((0,0,0),(0,1,0),ang))
    return out

def screws():
    out=[]
    for ang, ya, yb in PL:
        for dy in (-3.5,3.5):
            yc=(ya+yb)/2+dy
            s = (cq.Workplane("YZ").center(yc,13.2).circle(1.25).extrude(8).translate((0.6,0,0))
                 .union(cq.Workplane("YZ").center(yc,13.2).circle(2.4).workplane(offset=1.1).circle(1.25).loft().translate((-0.4,0,0))))
            out.append(s.rotate((0,0,0),(0,1,0),ang))
    return out

def cap():
    c = cyl_y(0,0,9.45,Y1-4,Y1).union(cyl_y(0,0,11.5,Y1,Y1+0.0001))
    c = cyl_y(0,0,10.15,Y1-3.5,Y1)
    c = c.cut(cyl_y(0,0,5.5,Y1-3.6,Y1-1)).cut(cyl_y(0,0,2.75,Y1-4,Y1+1))
    return c

def bearings():
    out=[]
    for y0 in (Y0+4, Y1-1-5+0.0):
        pass
    b1 = cyl_y(0,0,5.5,Y0+4,Y0+9).cut(cyl_y(0,0,2.5,Y0,Y0+10))
    b2 = cyl_y(0,0,5.5,Y1-3.5-5+2.5,Y1-1).cut(cyl_y(0,0,2.5,Y1-10,Y1+1))
    return [b1,b2]

def shaft():
    return cyl_y(0,0,2.5,-26.5,26.5)

# ---------- ROBOT ----------
DX, DZ = 88.0, 20.0     # asse drum
def place(w, dx=DX, dz=DZ): return w.translate((dx,0,dz))

def chassis():
    W = 35.0
    c = box(0, 66, -W, W, 5, 35)
    c = c.edges("|Z").fillet(4)
    inner = box(2, 64, -W+2, W-2, 6.5, 36)
    c = c.cut(inner)
    # bracci forcella
    for s in (1,-1):
        a = box(54, 98, 20 if s>0 else -26, 26 if s>0 else -20, 8, 32)
        a = a.union(cyl_y(DX,DZ,12, 20 if s>0 else -26, 26 if s>0 else -20))
        c = c.union(a)
    c = c.cut(cyl_y(DX,DZ,2.6,-30,30))
    # tasche alleggerimento bracci
    for s in (1,-1):
        c = c.cut(box(58, 74, (20 if s>0 else -26)-1, (26 if s>0 else -20)+1, 12, 28).translate((0,0,0)).intersect(box(58,74,-27,27,12,28)))
    # fori assi ruote e passaggio cinghia
    c = c.cut(cyl_y(22,20,2,-40,40))
    c = c.cut(box(60, 70, -19.5, -14.5, 9, 31))
    return c

def lid():
    l = box(0.5, 65.5, -34.5, 34.5, 35, 36.5).edges("|Z").fillet(3.5)
    l = l.cut(cyl_y(0,0,0.1,0,0.1).translate((0,0,0)))
    # foro interruttore + LED
    l = l.cut(cq.Workplane("XY").center(8,-22).rect(8,4).extrude(5).translate((0,0,34)))
    l = l.cut(cq.Workplane("XY").center(8,22).circle(1.6).extrude(5).translate((0,0,34)))
    return l

def wheel(s):
    y0 = 36 if s>0 else -48
    w = cyl_y(22,20,20,y0,y0+12).cut(cyl_y(22,20,13,y0+2,y0+10))
    w = w.union(cyl_y(22,20,13.01,y0+5,y0+7))
    w = w.cut(cyl_y(22,20,1.5,y0-1,y0+13))
    # spokes cut
    return w

def n20(s):
    # motoriduttore N20: riduttore 12x10x9 + motore 12x10x15 , asse lungo y
    yo = 33 if s>0 else -33
    d = -1 if s>0 else 1
    g = box(16,28, min(yo, yo+d*9), max(yo, yo+d*9), 15, 25)
    m = (cq.Workplane("XZ").center(22,20).rect(10,10).extrude(-15)
         .translate((0, min(yo+d*9, yo+d*24),0)))
    m = cyl_y(22,20,6, min(yo+d*9, yo+d*24), max(yo+d*9, yo+d*24)).intersect(box(17,27,-40,40,15,25))
    sh = cyl_y(22,20,1.5, min(yo, yo-d*8), max(yo, yo-d*8))
    return g.union(m).union(sh)

def weapon_motor():
    # brushless 1806 (Ø23 x 16) asse y, puleggia Ø8 lato -y
    m = cyl_y(48,20,11.5,-8,8)
    p = cyl_y(48,20,4,-19,-15).union(cyl_y(48,20,1.5,-15,-8))
    return m.union(p)

def belt():
    # O-ring: anello piatto tangente alle due pulegge (vista laterale), spessore 2 in y
    import math
    r1, r2 = 4.6, R-1.5+0.6
    sk = (cq.Workplane("XZ").center(48,20).circle(r1+1).extrude(-2)
          .union(cq.Workplane("XZ").center(DX,DZ).circle(r2+1).extrude(-2)))
    hull = (cq.Workplane("XZ").polyline([(48,20+r1+1),(DX,DZ+r2+1),(DX,DZ-r2-1),(48,20-r1-1)]).close().extrude(-2))
    inner = (cq.Workplane("XZ").center(48,20).circle(r1).extrude(-2)
          .union(cq.Workplane("XZ").center(DX,DZ).circle(r2).extrude(-2))
          .union(cq.Workplane("XZ").polyline([(48,20+r1),(DX,DZ+r2),(DX,DZ-r2),(48,20-r1)]).close().extrude(-2)))
    b = sk.union(hull).cut(inner)
    return b.translate((0,-18.5,0))

def battery():   return box(3,15,-18,18,8,26)
def rx():        return box(16,30,-8.5,8.5,18,23)      # ricevitore + ESC trazione
def esc_w():     return box(30,44,-30,-14,26,30)   # ESC arma
def switch():    return box(4,12,-24,-20,28,35)

def drum_assy(local=False):
    parts = {"drum": drum_body(), "plates": plates(), "screws": screws(), "cap": cap(),
             "bearings": bearings(), "shaft": shaft()}
    return parts

def to_compound(items):
    shapes=[]
    for it in items:
        if isinstance(it,list):
            for i in it: shapes.append(i.val())
        else: shapes.append(it.val())
    return cq.Compound.makeCompound(shapes)

def volumes():
    d=drum_body().val().Volume(); p=sum(x.val().Volume() for x in plates()); c=cap().val().Volume()
    ch=chassis().val().Volume(); l=lid().val().Volume()
    return dict(drum_ti_g=d*4.43e-3, cap_ti_g=c*4.43e-3, plates_steel_g=p*7.85e-3, chassis_pa12_g=ch*1.01e-3, lid_g=l*1.01e-3)

if __name__=="__main__":
    print({k:round(v,1) for k,v in volumes().items()})
