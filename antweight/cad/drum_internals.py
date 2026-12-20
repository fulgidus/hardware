# Interno del drum v6 (frame locale: asse = y, origine al centro del drum). mm.
import cadquery as cq
from model_v2 import box, cyl_y
from math import cos, sin, radians

R_SH, R_IN, L = 14.0, 12.4, 50.0
Y0, Y1 = -L/2, L/2
PL = ((0, -24.0, -15.0), (0, 15.0, 24.0), (180, -9.0, 9.0))
ARM_T = 5.0                         # spessore braccio (y)
AL0, AL1 = -25.5-ARM_T, -25.5       # braccio sinistro
AR0, AR1 = 25.5, 25.5+ARM_T         # braccio destro

def ring(r0,r1,y0,y1): return cyl_y(0,0,r1,y0,y1).cut(cyl_y(0,0,r0,y0-1,y1+1))
def holes_y(pts, r, y0, y1):
    return cq.Workplane("XZ").pushPoints(pts).circle(r).extrude(-(y1-y0)).translate((0,y0,0))
def polar(n, rad, a0=0): return [(rad*cos(radians(a0+i*360/n)), rad*sin(radians(a0+i*360/n))) for i in range(n)]

# --- corpo drum (Ti) ---
def _boss(a,ya,yb): return box(0,7,ya,yb,R_SH-2.5,R_SH+2.5).rotate((0,0,0),(0,1,0),a)
def _sh(a,ya,yb,r,x0,ln):
    yc=(ya+yb)/2; n=2 if (yb-ya)<15 else 3
    pts=[(yc+(i-(n-1)/2)*((yb-ya)-4)/max(n-1,1), R_SH+0.6) for i in range(n)]
    return cq.Workplane("YZ").pushPoints(pts).circle(r).extrude(ln).translate((x0,0,0)).rotate((0,0,0),(0,1,0),a)
def drum_body():
    b = ring(R_IN, R_SH, Y0, Y1)
    b = b.union(ring(11.5, R_IN+0.01, Y0, -19.0))                 # sede 6703 (Ø23) + spalla
    b = b.union(ring(10.0, R_IN+0.01, -20.5, -19.0))
    web = cyl_y(0,0,R_IN+0.01,1.5,3.0).cut(cyl_y(0,0,2.0,0,5))     # diaframma di trascinamento, 1,5 mm
    web = web.cut(holes_y([(0,7),(0,-7)],1.2,1,5))                 # fori per i perni del trascinatore
    web = web.cut(holes_y([(7.5,0),(-7.5,0)],3.6,1,5))             # alleggerimento
    b = b.union(web)
    endw = ring(7.0, R_IN+0.01, Y1-1.5, Y1)                        # fondo sottile
    endw = endw.union(ring(5.5, 7.0, 19.4, Y1)).union(ring(4.0, 5.5, Y1-0.6, Y1))   # mozzo sede 685 + battuta
    b = b.union(endw)
    for a,ya,yb in PL: b = b.union(_boss(a,ya,yb))
    for a,ya,yb in PL: b = b.cut(_sh(a,ya,yb,1.05,0,7))
    return b
def plates():
    out=[]
    for a,ya,yb in PL:
        p = box(-3,0,ya+0.2,yb-0.2,R_SH-2.3,R_SH+4.5)
        p = p.cut(_sh(0,ya,yb,1.35,-4,5)).cut(_sh(0,ya,yb,2.5,-4,2.2))
        out.append(p.rotate((0,0,0),(0,1,0),a))
    return out
def screws():
    return [_sh(0,ya,yb,1.25,-2,8).union(_sh(0,ya,yb,2.3,-3,1.2)).rotate((0,0,0),(0,1,0),a) for a,ya,yb in PL]

# --- lato sinistro: adattatore statore (Al 7075) + 6703 ---
def adapter():
    fl = cyl_y(0,0,12,AL0-2,AL0)                                   # flangia esterna al braccio
    sl = cyl_y(0,0,8.5,AL0,-16.5)                                  # manicotto Ø17 (anello interno 6703)
    a = fl.union(sl).cut(cyl_y(0,0,6.5,AL0-3,-18.5))               # foro Ø13 per i fili
    a = a.cut(cyl_y(0,0,2.0,-19,-16))                              # passaggio albero accorciato + seeger
    a = a.cut(holes_y(polar(4,6,45),1.1,-19,-16))                  # viti M2 statore (foratura 1806 da verificare)
    a = a.cut(box(-1.6,1.6,-19,-16,2.6,6.4))                       # asola uscita fili dallo statore
    a = a.cut(holes_y(polar(3,10.3,90),1.1,AL0-3,AL0+0.1))         # 3 viti M2 flangia-braccio
    a = a.cut(cq.Workplane("YZ").center(AL0+ARM_T/2,0).circle(1.6).extrude(-10).translate((0,0,0)))  # foro radiale verso il canale nel braccio (-x)
    return a
def bearing(ri, ro, y0, y1):
    w=y1-y0; t=(ro-ri)*0.28
    inner=ring(ri, ri+t, y0, y1); outer=ring(ro-t, ro, y0, y1)
    rb=(ro-ri)/2-t+0.15; rm=(ri+ro)/2
    ball=cq.Workplane("XY").add(cq.Solid.makeTorus(rm, min(rb, w/2-0.2), pnt=cq.Vector(0,(y0+y1)/2,0), dir=cq.Vector(0,1,0)))
    return [inner, outer, ball]
def b6703(): return bearing(8.5, 11.5, -24.5, -20.5)               # 17x23x4, sul manicotto
def b685():  return bearing(2.5, 5.5, 19.4, 24.4)                  # 5x11x5, nel fondo destro

# --- motore 1806 (semplificato) ---
def motor_fixed():
    base = cyl_y(0,0,9.5,-16.5,-15.2).cut(cyl_y(0,0,2,-17,-15))
    stator = cyl_y(0,0,9.0,-15.2,-8.5).cut(cyl_y(0,0,3.6,-16,-8))
    tube = ring(3.0,3.6,-15.2,-3.0)
    return base.union(stator).union(tube)
def motor_rotor():
    bell = ring(10.5,11.5,-15.0,-0.5).union(cyl_y(0,0,11.5,-2.0,-0.5).cut(cyl_y(0,0,1.5,-3,0)))
    mags = ring(9.3,10.5,-14.5,-8.0)
    shaft = cyl_y(0,0,1.5,-17.5,-0.5)
    clip = ring(1.2,2.6,-17.4,-16.9)
    return bell.union(mags).union(shaft).union(clip)
def motor_bearings():
    return bearing(1.5,3.0,-14.5,-12.5)+bearing(1.5,3.0,-5.5,-3.5)

# --- trascinatore (acciaio): disco avvitato alla campana, 2 perni nei fori del diaframma ---
def driver():
    d = cyl_y(0,0,9,-0.5,0.7).cut(holes_y(polar(2,4.5,0),1.1,-1,2))
    pins = holes_y([(0,7),(0,-7)],1.0,1.0,3.8)
    return d.union(pins)

# --- lato destro: perno fisso + vite ---
def stub():
    s = cyl_y(0,0,2.5,18.9,AR1).union(cyl_y(0,0,3.5,AR0,AR1))
    return s.cut(cyl_y(0,0,1.25,AR1-6,AR1+1))
def shim(): return ring(2.6,3.9,24.4,25.5)
def screw_r(): return cyl_y(0,0,1.5,AR1-5,AR1).union(cyl_y(0,0,2.75,AR1,AR1+2))

# --- tronconi dei bracci per la sezione ---
def arm_l():
    a = cyl_y(0,0,13,AL0,AL1).union(box(-30,0,AL0,AL1,-9,9)).cut(cyl_y(0,0,8.6,AL0-1,AL1+1))
    a = a.cut(holes_y(polar(3,10.3,90),1.0,AL0-1,AL1-2))
    tunnel = cq.Workplane("YZ").center(AL0+ARM_T/2,0).rect(3,3).extrude(-25).translate((-8.5,0,0))
    return a.cut(tunnel)
def arm_r():
    return cyl_y(0,0,8,AR0,AR1).union(box(-30,0,AR0,AR1,-7,7)).cut(cyl_y(0,0,3.5,AR0-1,AR1+1))

def parts():
    return dict(drum=drum_body(), plates=plates(), screws=screws(), adapter=adapter(), b6703=b6703(),
                mfix=motor_fixed(), mrot=motor_rotor(), mbear=motor_bearings(), driver=driver(),
                b685=b685(), stub=stub(), shim=shim(), screw_r=screw_r(), arm_l=arm_l(), arm_r=arm_r())

if __name__=="__main__":
    p=parts()
    v=lambda w: (sum(x.val().Volume() for x in w) if isinstance(w,list) else w.val().Volume())
    print({k:round(v(p[k])*rho,1) for k,rho in [("drum",4.43e-3),("plates",7.85e-3),("adapter",2.81e-3),("driver",7.85e-3),("stub",7.85e-3),("b6703",7.85e-3),("b685",7.85e-3)]})
