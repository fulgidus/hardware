# Bozzetto v2 — antweight drum. x avanti, y sinistra, z su, suolo z=0. mm.
import cadquery as cq

def box(x0,x1,y0,y1,z0,z1):
    return cq.Workplane("XY").box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
def cyl_y(x,z,r,y0,y1):
    return cq.Workplane("XZ").circle(r).extrude(-(y1-y0)).translate((x,y0,z))

# ---------- DRUM (locale: asse y) ----------
R_SH, R_IN, L = 14.0, 12.4, 50.0       # guscio Ti: Ø28 esterno, Ø23.8 interno (campana 1806 Ø23)
Y0, Y1 = -L/2, L/2
# placche: (angolo, y0, y1)  -> 2 laterali a 0°, 1 doppia centrale a 180°: bilanciato statico e dinamico
PL = ((0, -24.0, -15.0), (0, 15.0, 24.0), (180, -9.0, 9.0))
def _boss(ang, ya, yb):
    # rinforzo esterno dietro la placca (spalla), in sede: il colpo lo regge la spalla
    b = box(0, 7, ya, yb, R_SH-2.5, R_SH+2.5)
    return b.rotate((0,0,0),(0,1,0),ang)
def _holes(ang, ya, yb, r=1.25, x0=-4, length=12):
    yc=(ya+yb)/2; n = 2 if (yb-ya)<15 else 3
    pts=[(yc+(i-(n-1)/2)*((yb-ya)-4)/max(n-1,1), R_SH+0.6) for i in range(n)] if n>1 else [(yc,R_SH+0.6)]
    h=cq.Workplane("YZ").pushPoints(pts).circle(r).extrude(length).translate((x0,0,0))
    return h.rotate((0,0,0),(0,1,0),ang)
def drum_body():
    b = cyl_y(0,0,R_SH,Y0,Y1).cut(cyl_y(0,0,R_IN,Y0-1,Y1-3))       # guscio aperto lato -y (motore), fondo lato +y
    b = b.cut(cyl_y(0,0,5.5,Y1-3.1,Y1+1))                            # sede cuscinetto 685 nel fondo
    for a,ya,yb in PL: b = b.union(_boss(a,ya,yb))
    for a,ya,yb in PL: b = b.cut(_holes(a,ya,yb,1.05,0,7))           # filetti M2.5 nella spalla
    # flangia interna lato motore: si avvita alla campana del 1806
    fl = cyl_y(0,0,R_IN+0.01,Y0+16,Y0+18).cut(cyl_y(0,0,4,Y0+15,Y0+19))
    fl = fl.cut(cq.Workplane("XZ").pushPoints([(6,0),(-6,0),(0,6),(0,-6)]).circle(1.0).extrude(-3).translate((0,Y0+15.5,0)))
    return b.union(fl)
def plates():
    out=[]
    for a,ya,yb in PL:
        p = box(-3, 0, ya+0.2, yb-0.2, R_SH-2.3, R_SH+4.5)
        p = p.cut(_holes(0,ya,yb,1.35,-4,5)).cut(_holes(0,ya,yb,2.5,-4,2.2))
        out.append(p.rotate((0,0,0),(0,1,0),a))
    return out
def screws():
    out=[]
    for a,ya,yb in PL:
        s=_holes(0,ya,yb,1.25,-2,8).union(_holes(0,ya,yb,2.3,-3,1.2))
        out.append(s.rotate((0,0,0),(0,1,0),a))
    return out
def motor():
    # 1806 outrunner: statore fisso al braccio sinistro, campana (Ø23 x 14) gira col drum
    bell = cyl_y(0,0,11.5,Y0+2,Y0+16)
    base = cyl_y(0,0,8,Y0-1,Y0+2)
    return bell.union(base)
def stub_shaft():   return cyl_y(0,0,2.5,Y1-4,Y1+6.5)
def bearing_685():  return cyl_y(0,0,5.5,Y1-3,Y1+0.0).cut(cyl_y(0,0,2.5,Y1-4,Y1+1))

# ---------- ROBOT ----------
DX, DZ = 90.0, 20.0
def place(w): return w.translate((DX,0,DZ))
CW = 40.0       # semilarghezza telaio
WY0, WY1 = 25.0, 35.0   # ruote interne: |y| fra 25 e 35
AX = 24.0       # asse ruote

def chassis():
    c = box(0, 70, -CW, CW, 5, 35).edges("|Z").fillet(5)
    c = c.cut(box(1.6, 68.4, -CW+1.6, CW-1.6, 6.6, 36))
    # finestre per le ruote nel fondo (e nel coperchio): ruote sporgono sopra e sotto
    for s in (1,-1):
        c = c.cut(box(AX-21, AX+21, min(s*WY0,s*WY1)-1, max(s*WY0,s*WY1)+1, 4, 8))
        c = c.cut(cyl_y(AX,20,1.6, s*CW-s*3 if s<0 else CW-3, CW+1) if s>0 else cyl_y(AX,20,1.6,-CW-1,-CW+3))
    # bracci del drum (in avanti dai fianchi)
    for s in (1,-1):
        y0,y1 = (25.5,31.5) if s>0 else (-31.5,-25.5)
        a = box(56, DX, y0, y1, 7, 33).union(cyl_y(DX,DZ,13,y0,y1))
        a = a.cut(box(62, 80, y0-1, y1+1, 13, 27))   # alleggerimento
        c = c.union(a)
    c = c.cut(cyl_y(DX,DZ,2.6,-40,40))
    return c
def lid():
    l = box(0, 70, -CW, CW, 35, 36.5).edges("|Z").fillet(5)
    for s in (1,-1):
        l = l.cut(box(AX-21, AX+21, min(s*WY0,s*WY1)-1, max(s*WY0,s*WY1)+1, 34, 38))
    l = l.cut(cq.Workplane("XY").center(60,-10).rect(8,4).extrude(5).translate((0,0,34)))
    l = l.cut(cq.Workplane("XY").center(60,10).circle(1.6).extrude(5).translate((0,0,34)))
    return l
def wheel(s):
    y0,y1 = (WY0,WY1) if s>0 else (-WY1,-WY0)
    w = cyl_y(AX,20,20,y0,y1)
    w = w.cut(cyl_y(AX,20,14,y0+1.5,y1-1.5) if False else cyl_y(AX,20,0.01,0,0.01))
    w = w.cut(cyl_y(AX,20,1.5,y0-1,y1+1))
    return w
def n20(s):
    # riduttore 12x10x9 accanto alla ruota, motore verso il centro
    yg0,yg1 = (16,25) if s>0 else (-25,-16)
    ym0,ym1 = (2,16) if s>0 else (-16,-2)
    g = box(AX-6, AX+6, yg0, yg1, 15, 25)
    m = cyl_y(AX,20,6,ym0,ym1).intersect(box(AX-5,AX+5,-40,40,15,25))
    return g.union(m)
def battery():  return box(44, 56, -18, 18, 8, 26)       # LiPo 3S davanti all'asse ruote
def rx():       return box(4, 18, -12, 12, 12, 17)       # Malenki Nano
def esc_w():    return box(44, 58, -15, 3, 27, 31)       # ESC arma sopra la batteria
def switch():   return box(56, 64, -14, -6, 28, 35)
def skid(s, top):
    # cuscinetto di appoggio 685 (Ø11 x 5) avvitato sul fianco esterno del braccio
    y0,y1 = (31.5,36.5) if s>0 else (-36.5,-31.5)
    z = 5.5 if not top else 34.5
    b = cyl_y(76, z, 5.5, y0, y1).cut(cyl_y(76,z,2.5,y0-1,y1+1))
    return b
def skid_screw(s, top):
    y0,y1 = (31.5,37.5) if s>0 else (-37.5,-31.5)
    z = 5.5 if not top else 34.5
    return cyl_y(76,z,2.4,y0,y1)
def arm_lugs():
    # orecchie dei bracci che portano i perni dei cuscinetti
    out=[]
    for s in (1,-1):
        y0,y1 = (25.5,31.5) if s>0 else (-31.5,-25.5)
        out.append(box(70, 82, y0, y1, 0.5, 39.5).union(cyl_y(76,5.5,6,y0,y1)).union(cyl_y(76,34.5,6,y0,y1)))
    return out

def drum_parts():
    return {"drum":drum_body(),"plates":plates(),"screws":screws(),"motor":motor(),"bearing":bearing_685(),"shaft":stub_shaft()}

def to_compound(items):
    sh=[]
    for it in items:
        for i in (it if isinstance(it,list) else [it]): sh.append(i.val())
    return cq.Compound.makeCompound(sh)

if __name__=="__main__":
    ti=drum_body().val().Volume()*4.43e-3
    pl=sum(p.val().Volume() for p in plates())*7.85e-3
    ch=(chassis().union(arm_lugs()[0]).union(arm_lugs()[1])).val().Volume()*1.01e-3
    print(dict(drum_ti=round(ti,1), plates=round(pl,1), chassis_pa12=round(ch,1), lid=round(lid().val().Volume()*1.01e-3,1)))
