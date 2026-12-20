# Modello parametrico v8. x avanti, y sinistra, z su, suolo z=0. mm.
# Uso: from model import build; parts = build(schema.load())
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.dirname(HERE))
import cadquery as cq

# densità in g/mm3, con la fonte (vedi tavola 5)
RHO = {"PA12": 1.01e-3, "TPU": 1.22e-3, "Ti": 4.43e-3, "Al": 2.81e-3, "St": 7.85e-3}
RHO_SRC = {"PA12": "HP PA12 MJF, scheda Proto3000 (ASTM D792)", "TPU": "TPU 95A, scheda Ultimaker",
           "Ti": "Ti-6Al-4V grado 5, AZoM 4,43-4,51", "Al": "Al 7075", "St": "acciaio / Hardox 500"}

# ---------------- primitive ----------------
def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0, centered=False).translate((x0, y0, z0))
def cyl_y(x, z, r, y0, y1):
    return cq.Workplane("XZ").circle(r).extrude(-(y1-y0)).translate((x, y0, z))
def ring(r0, r1, y0, y1): return cyl_y(0, 0, r1, y0, y1).cut(cyl_y(0, 0, r0, y0-1, y1+1))
def rot(w, a): return w.rotate((0, 0, 0), (0, 1, 0), a)
def seg(p, q, r):
    v = cq.Vector(*q)-cq.Vector(*p)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, v.Length, cq.Vector(*p), v.normalized()))
def prof_y(pts, y0, y1):
    """Profilo nel piano XZ (punti (x, z)), estruso fra y0 e y1."""
    return cq.Workplane("XZ").polyline(pts).close().extrude(-(y1-y0)).translate((0, y0, 0))
def mirror(w, s): return w if s > 0 else w.mirror("XZ")
def L(x): return x if isinstance(x, list) else [x]

def hexgrid_y(x0, x1, z0, z1, y0, y1, cell, wall):
    """Grata a nido d'ape: lastra continua nel rettangolo (x0..x1, z0..z1), spessore y0..y1,
    con fori esagonali a punta in alto. Distanza tra lati piatti = cell, parete costante = wall
    fra fori vicini e almeno wall verso il bordo. Il motivo è centrato nel rettangolo."""
    g = box(x0, x1, y0, y1, z0, z1)
    pitch = cell + wall                 # passo tra centri sulla stessa fila (lati piatti verticali)
    dz = pitch*math.sqrt(3)/2           # passo tra file sfalsate di mezzo passo
    R = cell/math.sqrt(3)               # raggio ai vertici (vertici in alto e in basso)
    W, H = x1-x0, z1-z0
    nrow = int((H - 2*wall - 2*R)//dz) + 1 if H >= 2*wall + 2*R else 0
    pts = []
    if nrow:
        zc0 = z0 + (H - (nrow-1)*dz)/2
        for r in range(nrow):
            off = pitch/2 if r % 2 else 0.0
            # fori interi: centro ad almeno wall + cell/2 dal bordo laterale
            xs, xe = x0 + wall + cell/2, x1 - wall - cell/2
            n_full = int((xe - xs)//pitch) + 1 if xe >= xs else 0
            if n_full == 0: continue
            # stessa griglia per tutte le file: allineo la fila pari al centro, la dispari sfalsata
            span_even = (int((xe - xs)//pitch))*pitch
            xb = x0 + (W - span_even)/2
            x = xb + off
            while x <= xe + 1e-6:
                if x >= xs - 1e-6: pts.append((x, zc0 + r*dz))
                x += pitch
    if pts:
        hexpts = [(R*math.cos(math.radians(90+60*k)), R*math.sin(math.radians(90+60*k))) for k in range(6)]
        holes = None
        for (x, z) in pts:
            h = cq.Workplane("XZ").polyline(hexpts).close().extrude(-(y1-y0+2)).translate((x, y0-1, z))
            holes = h if holes is None else holes.union(h)
        g = g.cut(holes)
    return g

# ================= GEOMETRIA DERIVATA =================
class G: pass
def geom(p):
    g = G()
    g.WR = p.ruota_d/2; g.AZ = g.WR; g.AX = g.WR + 3.0
    g.Z0 = g.AZ - p.corpo_h/2; g.Z1 = g.AZ + p.corpo_h/2
    g.XR = p.corpo_l
    g.R_TIP = p.r_punte; g.DZ = g.AZ
    g.DX = g.XR + 5.0 + g.R_TIP
    g.SKX = g.DX; g.SKR = 4.0; g.SKW = 3.0   # pattini: cuscinetti MR83ZZ 3x8x3
    g.PT = p.crociera_t; g.YS = p.crociera_y
    g.Y_OUT = g.YS + max(g.PT, p.dente_a)/2              # facce esterne di crociere/denti
    g.ARM_IN = round(g.Y_OUT + 3.0, 1)                    # 3 mm per la testa della vite del dente
    g.ARM_T = p.braccio_t
    g.RAIL0, g.RAIL1 = g.ARM_IN, g.ARM_IN + g.ARM_T
    g.WY0 = g.RAIL1 + 5.0; g.WY1 = g.WY0 + p.ruota_l
    g.GY0 = g.WY1 + 0.6
    g.XP = g.AX + g.WR + 1.0                              # fronte delle protezioni ruota
    g.US = g.R_TIP - p.dente_h + 0.5                      # base del tenone a coda di rondine
    return g

# ================= DRUM (frame locale: asse = y, origine al centro) =================
SPACER_R = 14.8
def spider_2d(p, g):
    """Crociera piana (2D nel piano XZ, asse u = x locale). Pezzo uguale per i due lati."""
    w0 = p.braccio_w; w1 = max(3.6, w0-2)
    arm = lambda: cq.Workplane("XZ").polyline([(6, -w0/2), (g.US, -w1/2), (g.US, w1/2), (6, w0/2)]).close()
    tenon = lambda: cq.Workplane("XZ").polyline([(g.US-0.01, -1.7), (g.US+2.5, -2.6), (g.US+2.5, 2.6), (g.US-0.01, 1.7)]).close()
    lobe = lambda: cq.Workplane("XZ").polyline([(6, -2.75), (SPACER_R, -2.75), (SPACER_R, 2.75), (6, 2.75)]).close()
    return arm, tenon, lobe

def spider(p, g, ang, yc):
    PT = g.PT
    arm, tenon, lobe = spider_2d(p, g)
    s = cq.Workplane("XZ").circle(8.0).extrude(-PT)
    for a in (0, 180):
        s = s.union(rot(arm().extrude(-PT), a)).union(rot(tenon().extrude(-PT), a))
    for a in (90, 270):
        s = s.union(rot(lobe().extrude(-PT), a)).union(rot(cq.Workplane("XZ").center(SPACER_R, 0).circle(2.75).extrude(-PT), a))
    s = s.cut(cq.Workplane("XZ").circle(5.0).extrude(-PT))                                   # sede MR106ZZ Ø10
    holes = [(SPACER_R*math.cos(math.radians(a)), SPACER_R*math.sin(math.radians(a))) for a in (0, 90, 180, 270)]
    s = s.cut(cq.Workplane("XZ").pushPoints(holes).circle(1.1).extrude(-PT))                 # 4 fori distanziali
    s = s.cut(cq.Workplane("XZ").pushPoints([(7.0, 0), (-7.0, 0)]).circle(1.3).extrude(-PT))   # fori perni trascinatore
    s = s.cut(cq.Workplane("XZ").pushPoints([(g.US+1.25, 0), (-(g.US+1.25), 0)]).circle(0.8).extrude(-PT))  # filetto M2 vite dente
    return rot(s, ang).translate((0, yc-PT/2, 0))

def tooth(p, g, a, yc):
    """Dente Hardox simmetrico (due facce d'attacco piatte: gira nei due versi), coda di rondine assiale."""
    hw = p.dente_w/2; u0 = g.R_TIP - p.dente_h; TA = p.dente_a
    t = cq.Workplane("XZ").polyline([(u0, -hw), (g.R_TIP-0.8, -hw), (g.R_TIP, -hw+0.8), (g.R_TIP, hw-0.8), (g.R_TIP-0.8, hw), (u0, hw)]).close().extrude(-TA)
    slot = cq.Workplane("XZ").polyline([(u0-1, -1.75), (g.US-0.02, -1.75), (g.US+2.55, -2.65), (g.US+2.55, 2.65), (g.US-0.02, 1.75), (u0-1, 1.75)]).close().extrude(-TA-2).translate((0, -1, 0))
    t = t.cut(slot)
    t = t.cut(cq.Workplane("XZ").center(g.US+1.25, 0).circle(1.1).extrude(-TA-2).translate((0, -1, 0)))  # foro vite M2 passante
    return rot(t, a).translate((0, yc-TA/2, 0))

def tooth_screw(p, g, a, yc):
    TA = p.dente_a
    s = cq.Workplane("XZ").center(g.US+1.25, 0).circle(1.0).extrude(-TA).translate((0, yc-TA/2, 0))
    h = cq.Workplane("XZ").center(g.US+1.25, 0).circle(1.9).extrude(-1.3).translate((0, yc+TA/2 if yc > 0 else yc-TA/2-1.3, 0))
    return rot(s.union(h), a)

def spacers(p, g):
    """4 distanziali Al filettati M2 femmina-femmina (uno per razza) + 8 viti M2x6 Ti corte, avvitate da fuori."""
    out = []; scr = []
    yi = g.YS - g.PT/2; yo = g.YS + g.PT/2
    for a in (0, 90, 180, 270):      # collegano tutte le razze delle due crociere
        x, z = SPACER_R*math.cos(math.radians(a)), -SPACER_R*math.sin(math.radians(a))
        out.append(cyl_y(x, z, p.distanz_d/2, -yi, yi).cut(cyl_y(x, z, 0.8, -yi-1, yi+1)))   # foro da filettare M2
        for sg in (1, -1):
            sc = cyl_y(x, z, 1.0, yo-6, yo).union(cyl_y(x, z, 1.9, yo, yo+1.3))
            scr.append(sc if sg > 0 else sc.mirror("XZ"))
    return out, scr

def bearing(ri, ro, y0, y1):
    w = y1-y0; t = (ro-ri)*0.28
    inner = ring(ri, ri+t, y0, y1); outer = ring(ro-t, ro, y0, y1)
    rb = (ro-ri)/2-t+0.15; rm = (ri+ro)/2
    ball = cq.Workplane("XY").add(cq.Solid.makeTorus(rm, min(rb, w/2-0.2), pnt=cq.Vector(0, (y0+y1)/2, 0), dir=cq.Vector(0, 1, 0)))
    return [inner, outer, ball]

def drum(p, g):
    YS, PT = g.YS, g.PT
    yf = -YS + PT/2 + 0.9                                   # faccia esterna della flangia motore
    d = {}
    d["spiders"] = [spider(p, g, 0, -YS), spider(p, g, 90, YS)]
    d["teeth"] = [tooth(p, g, 0, -YS), tooth(p, g, 180, -YS), tooth(p, g, 90, YS), tooth(p, g, 270, YS)]
    d["tscrews"] = [tooth_screw(p, g, 0, -YS), tooth_screw(p, g, 180, -YS), tooth_screw(p, g, 90, YS), tooth_screw(p, g, 270, YS)]
    d["spacers"], d["sscrews"] = spacers(p, g)
    d["bearings"] = bearing(3.0, 5.0, -YS-PT/2, -YS+PT/2) + bearing(3.0, 5.0, YS-PT/2, YS+PT/2)
    # perni cavi fissi Ø6, uguali sui due lati (testa Ø12 fuori dal braccio)
    def stub(s):
        y_arm_out = -(g.ARM_IN+g.ARM_T)
        st = cyl_y(0, 0, 3.0, y_arm_out, yf).union(cyl_y(0, 0, 6.0, y_arm_out-1.5, y_arm_out)).cut(cyl_y(0, 0, 1.8, -60, 0))
        return mirror(st, -s) if s > 0 else st
    d["stubs"] = [stub(-1), stub(1)]
    fl = cyl_y(0, 0, 9.0, yf, yf+1.4).union(cyl_y(0, 0, 4.2, yf-0.8, yf)).cut(cyl_y(0, 0, 1.8, -40, 40)).cut(cyl_y(0, 0, 3.05, yf-2, yf))
    fl = fl.cut(cq.Workplane("XZ").pushPoints([(6, 0), (-6, 0)]).circle(1.6).extrude(-2).translate((0, yf-0.1, 0)))
    d["flange"] = fl
    # motore 1806 (statore sulla flangia, campana che gira)
    yb = yf + 1.4
    base = cyl_y(0, 0, 9.5, yb, yb+1.3); stator = cyl_y(0, 0, 9.0, yb+1.3, yb+8.0).cut(cyl_y(0, 0, 3.6, yb, yb+9))
    d["mfix"] = base.union(stator).union(ring(3.0, 3.6, yb+1.3, yb+13.5))
    bell = ring(10.5, 11.5, yb+1.5, yb+16.0).union(cyl_y(0, 0, 11.5, yb+14.5, yb+16.0).cut(cyl_y(0, 0, 1.5, yb+14, yb+17)))
    d["mrot"] = bell.union(ring(9.3, 10.5, yb+2.0, yb+8.5)).union(cyl_y(0, 0, 1.5, yb+0.6, yb+16.0))
    ytop = yb + 16.0
    pins = cq.Workplane("XZ").pushPoints([(0, 7.0), (0, -7.0)]).circle(1.25).extrude(-((YS-PT/2+2.5)-(ytop+1.4))).translate((0, ytop+1.4, 0))
    drv = box(-2.5, 2.5, ytop, ytop+1.4, -8.5, 8.5).union(cyl_y(0, 0, 4.0, ytop, ytop+1.4)).union(pins)   # barretta a 2 perni
    d["driver"] = drv
    # fili: statore -> foro del perno sinistro -> canale nel braccio
    y_arm_mid = -(g.ARM_IN + g.ARM_T/2)
    pts = [(0, yb+0.8, 4.2), (0, yf, 1.0), (0, yf-2, 0), (0, y_arm_mid, 0), (-6, y_arm_mid, 0), (-30, y_arm_mid, 0)]
    w = None
    for dz, dx in ((0.5, 0), (-0.28, 0.45), (-0.28, -0.45)):
        q = [(x+dx, y, z+dz) for x, y, z in pts]
        for a, b in zip(q[:-1], q[1:]):
            sgm = seg(a, b, 0.42); w = sgm if w is None else w.union(sgm)
    d["wires"] = w
    return d

DRUM_MAT = {"spiders": None, "teeth": "St", "tscrews": "Ti", "spacers": "Al", "sscrews": "Ti", "stubs": "Ti",
            "flange": "Al", "driver": "Ti"}
ROTATING = ("spiders", "teeth", "tscrews", "spacers", "sscrews", "driver")

# ================= TELAIO (nylon PA12 MJF) =================
def rail(p, g, s=1):
    y0, y1 = g.RAIL0, g.RAIL1; ym = (y0+y1)/2; Z0, Z1, XR = g.Z0, g.Z1, g.XR
    a, wb = p.ala_t, p.anima_t
    r = box(0, XR, y0, y1, Z0, Z0+a).union(box(0, XR, y0, y1, Z1-a, Z1)).union(box(0, XR, ym-wb/2, ym+wb/2, Z0, Z1))
    for x0 in (0, XR*0.38, XR-2):
        r = r.union(box(x0, x0+1.5, y0, y1, Z0, Z1))
    r = r.union(box(g.AX-8, g.AX+8, y0, y1, g.AZ-7, g.AZ+7)).cut(box(g.AX-6.05, g.AX+6.05, y0-1, y1+1, g.AZ-5.05, g.AZ+5.05))
    for pp, qq in (((2, Z0+a), (g.AX-8, g.AZ-7)), ((2, Z1-a), (g.AX-8, g.AZ+7)), ((XR-2, Z0+a), (g.AX+8, g.AZ-7)), ((XR-2, Z1-a), (g.AX+8, g.AZ+7))):
        r = r.union(seg((pp[0], ym, pp[1]), (qq[0], ym, qq[1]), 1.6).intersect(box(0, XR, y0, y1, Z0, Z1)))
    hb = 8.0
    armp = [(XR-2, Z0+4), (XR-2, Z1-4), (g.DX, g.DZ+hb), (g.DX, g.DZ-hb)]
    arm = prof_y(armp, y0, y1)
    pk = [(XR+1, Z0+7), (XR+1, Z1-7), (g.DX-9.5, g.DZ+5.2), (g.DX-9.5, g.DZ-5.2)]
    arm = arm.cut(prof_y(pk, y0-1, ym-wb/2-0.15)).cut(prof_y(pk, ym+wb/2+0.15, y1+1))
    boss = cyl_y(g.DX, g.DZ, 8.5, y0, y1)
    top = 2*g.AZ - g.SKR
    # estremità della traversa: occhiello r2,5 attorno al perno M3 -> il cuscinetto (r4) sporge 1,5 mm sotto e 1 mm davanti
    bar = box(g.SKX-3, g.SKX+3, y0, y1, g.SKR, top).union(cyl_y(g.SKX, g.SKR, 2.5, y0, y1)).union(cyl_y(g.SKX, top, 2.5, y0, y1))
    bar = bar.cut(box(g.SKX-1.5, g.SKX+1.5, y0-1, y1+1, g.SKR+7, g.DZ-9)).cut(box(g.SKX-1.5, g.SKX+1.5, y0-1, y1+1, g.DZ+9, top-7))
    r = r.union(arm).union(boss).union(bar)
    r = r.cut(cyl_y(g.DX, g.DZ, 3.05, 0, 60)).cut(cyl_y(g.SKX, g.SKR, 1.5, 0, 60)).cut(cyl_y(g.SKX, top, 1.5, 0, 60))
    r = r.cut(box(XR-4, g.DX-6, ym-1.2, ym+1.2, g.DZ-1.2, g.DZ+1.2))      # canale fili
    return mirror(r, s)

def outriggers(p, g, s=1):
    o = None
    for x0 in (0.0, g.XP):
        for z0 in (g.Z0, g.Z1-4):
            b = box(x0, x0+3, g.RAIL1, g.GY0, z0, z0+4); o = b if o is None else o.union(b)
    o = o.union(box(g.XP, g.XP+3, g.RAIL1, g.RAIL1+2.5, g.Z0, g.Z1))
    return mirror(o, s)

def rib(g, x0):
    r = box(x0, x0+2, -g.RAIL0, g.RAIL0, g.Z0, g.Z1).cut(box(x0-1, x0+3, -g.RAIL0+3, g.RAIL0-3, g.Z0+3, g.Z1-3))
    return r.union(box(x0+0.4, x0+1.6, -g.RAIL0, g.RAIL0, g.Z0, g.Z1).cut(box(x0, x0+2, -g.RAIL0+3, g.RAIL0-3, g.Z0+3, g.Z1-3)))

PANEL_PTS = lambda g: [(1.5, 15), (1.5, -15), (g.XR-1.5, 15), (g.XR-1.5, -15)]
def frame(p, g):
    f = rail(p, g, 1).union(rail(p, g, -1)).union(outriggers(p, g, 1)).union(outriggers(p, g, -1))
    f = f.union(rib(g, 0)).union(rib(g, g.XR*0.38)).union(rib(g, g.XR-2))
    f = f.cut(box(g.XR-3, g.XR+1, -g.RAIL0-1, -g.RAIL0+2, g.DZ-1.5, g.DZ+1.5))
    f = f.cut(cq.Workplane("XY").pushPoints(PANEL_PTS(g)).circle(0.8).extrude(6).translate((0, 0, g.Z1-5)))
    f = f.cut(cq.Workplane("XY").pushPoints(PANEL_PTS(g)).circle(0.8).extrude(6).translate((0, 0, g.Z0-1)))
    return f

# ================= SCOCCA =================
def panel(p, g, top=True):
    t = p.pannello_t; z = g.Z1 if top else g.Z0 - t; sz = 1 if top else -1
    pl = box(0, g.XR, -g.RAIL1, g.RAIL1, z, z+t).edges("|Z").fillet(2)
    zc = z+t if top else z-1.2
    pl = pl.union(box(3, g.XR-3, -0.6, 0.6, zc, zc+1.2)).union(box(g.XR*0.45, g.XR*0.45+2, -g.RAIL1+3, g.RAIL1-3, zc, zc+1.2))
    pl = pl.cut(cq.Workplane("XY").pushPoints(PANEL_PTS(g)).circle(1.1).extrude(t+4).translate((0, 0, z-2)))
    if top:
        pl = pl.cut(cq.Workplane("XY").center(7, 19).rect(5, 4).extrude(t+4).translate((0, 0, z-2)))
    return pl

def roof(p, g):
    """Paraurti posteriore a tetto: spigolo a metà altezza, il robot non resta in piedi sul dorso."""
    t = p.tetto_t; sp = p.tetto_sp; Z0, Z1, AZ = g.Z0, g.Z1, g.AZ
    W = g.GY0 + max(p.prot_dav_t, p.prot_die_t)
    k = t*math.hypot(sp, AZ-Z0)/(AZ-Z0)
    prof = [(0.0, Z0), (-sp, AZ), (0.0, Z1), (0.0, Z1 - t*1.8), (-sp + k, AZ), (0.0, Z0 + t*1.8)]
    return prof_y(prof, -W, W)

def guard(p, g, s=1):
    Z0, Z1 = g.Z0, g.Z1; tf, tr = p.prot_dav_t, p.prot_die_t; xm = g.AX - 3
    gr = box(xm, g.XP+3, g.GY0, g.GY0+tf, Z0, Z1)
    gr = gr.cut(cyl_y(g.AX, g.AZ, 2.0, g.GY0-1, g.GY0+tf+1))
    rear = hexgrid_y(4, xm, Z0+4, Z1-4, g.GY0, g.GY0+tr, p.hex_cella, p.hex_parete)
    frame_ = box(0, xm, g.GY0, g.GY0+tr, Z0, Z1).cut(box(4, xm, g.GY0-1, g.GY0+tr+1, Z0+4, Z1-4))
    gr = gr.union(frame_).union(rear)
    for x in (1.5, g.XP+1.5):
        for z in (Z0+2, Z1-2):
            gr = gr.cut(cyl_y(x, z, 1.1, g.GY0-1, g.GY0+tf+1))
    return mirror(gr, s)

# ================= RUOTE =================
def hub(p, g, s=1):
    y0, y1 = g.WY0, g.WY1; R = g.WR - p.pneu_t; ct = p.cerchio_t; dt = p.disco_t
    rim = ring(R-ct, R, y0, y1).union(ring(R-ct-0.8, R, y0, y0+0.8)).union(ring(R-ct-0.8, R, y1-0.8, y1))
    ym = (y0+y1)/2
    web = ring(4.0, R-ct+0.1, ym-dt/2, ym+dt/2)
    rr = (R-ct+4)/2; hr = min(9.0, (R-ct-4)/2-1.2)
    for k in range(5):
        a = math.radians(72*k); web = web.cut(cyl_y(rr*math.cos(a), -rr*math.sin(a), hr, y0, y1))
    h = rim.union(web).union(ring(1.5, 4.0, y0+2, y1-2)).cut(box(-0.6, 0.6, y0-1, y1+1, -2.0, -1.0))
    return mirror(h.translate((g.AX, 0, g.AZ)), s)
def tyre(p, g, s=1):
    return mirror(ring(g.WR-p.pneu_t, g.WR, g.WY0, g.WY1).translate((g.AX, 0, g.AZ)), s)

# ================= COMPRATI (solo ingombri) =================
def bought(p, g):
    AX, AZ = g.AX, g.AZ
    def n20(s):
        gb = box(AX-6, AX+6, g.RAIL0-0.6, g.RAIL1+3.4, AZ-5, AZ+5)
        m = cyl_y(AX, AZ, 6, g.RAIL0-15.6, g.RAIL0-0.6).intersect(box(AX-6, AX+6, -60, 60, AZ-5, AZ+5))
        return mirror(gb.union(m).union(cyl_y(AX, AZ, 1.5, g.RAIL1+3.4, g.WY1-1)), s)
    return dict(n20=[n20(1), n20(-1)],
                battery=box(2.0, 17.0, -15.5, 15.5, AZ-13.5, AZ+13.5),
                rx=box(g.XR*0.38+2.5, g.XR*0.38+5.5, -12, 12, g.Z0+2, g.Z1-2),
                esc=box(g.XR-6.5, g.XR-2.5, -9, 9, AZ-6, AZ+6),
                switch=box(4.5, 9.5, 17.0, 21.0, g.Z1-10, g.Z1+p.pannello_t))

def skids(g):
    out = []
    for s in (1, -1):
        for z in (g.SKR, 2*g.AZ-g.SKR):
            out.extend(mirror(b.translate((g.SKX, 0, z)), s) for b in bearing(1.5, g.SKR, g.RAIL1+0.3, g.RAIL1+0.3+g.SKW))
    return out

def panel_screws(p, g):
    # viti M2 a testa bombata ISO 7380 (testa Ø3,5 x 1,1)
    out = []
    for x, y in PANEL_PTS(g):
        out.append(cq.Workplane("XY").center(x, y).circle(1.0).extrude(5).translate((0, 0, g.Z1-4)).union(
            cq.Workplane("XY").center(x, y).circle(1.75).extrude(1.1).translate((0, 0, g.Z1+p.pannello_t))))
        out.append(cq.Workplane("XY").center(x, y).circle(1.0).extrude(5).translate((0, 0, g.Z0-1)).union(
            cq.Workplane("XY").center(x, y).circle(1.75).extrude(1.1).translate((0, 0, g.Z0-p.pannello_t-1.1))))
    for s in (1, -1):
        for x in (1.5, g.XP+1.5):
            for z in (g.Z0+2, g.Z1-2):
                tt = p.prot_die_t if x < 30 else p.prot_dav_t
                out.append(mirror(cyl_y(x, z, 1.0, g.GY0-4, g.GY0+tt).union(cyl_y(x, z, 1.75, g.GY0+tt, g.GY0+tt+1.1)), s))
    return out

# ================= ASSIEME =================
def build(p):
    g = geom(p)
    d = drum(p, g)
    r = dict(frame=frame(p, g), top=panel(p, g, True), bottom=panel(p, g, False), roof=roof(p, g),
             guards=[guard(p, g, 1), guard(p, g, -1)], hubs=[hub(p, g, 1), hub(p, g, -1)], tyres=[tyre(p, g, 1), tyre(p, g, -1)],
             skids=skids(g), pscrews=panel_screws(p, g))
    r.update(bought(p, g))
    return g, d, r

CHASSIS_MAT = {"frame": "PA12", "top": "PA12", "bottom": "PA12", "roof": "PA12", "guards": "PA12", "hubs": "PA12",
               "tyres": "TPU", "pscrews": "Ti"}
