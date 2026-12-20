# Tavole SVG del v8, generate dai parametri. Uso: python3 sheets.py [cartella]  (default: out/)
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import cadquery as cq
import schema
from model import build, L, tooth, tooth_screw, spider   # prima di render_lib: nella cartella sopra c'è un altro model.py
import report
import render_lib
from render_lib import View, VIEWS, iso_dir, label, dim, sheet, qlabel, FONT

def comp(items): return cq.Compound.makeCompound([x.val() for it in items for x in L(it)])
def fmt(x, n=1): return f"{x:.{n}f}".replace('.', ',')
def ground(V, a, b, top, txt, dashed=False):
    (x1, y1), (x2, y2) = V.p(a), V.p(b); sg = -1 if top else 1
    o = f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#000" stroke-width="1.4" {"stroke-dasharray=\"8,4\"" if dashed else ""}/>'
    for k in range(int(abs(x2-x1)/9)+1):
        xx = min(x1, x2)+k*9; o += f'<line x1="{xx:.1f}" y1="{y1:.1f}" x2="{xx-6:.1f}" y2="{y1+7*sg:.1f}" stroke="#000" stroke-width="0.5"/>'
    return o + f'<text x="{max(x1, x2)+6:.1f}" y="{y2+4:.1f}" font-size="10.5" {FONT}>{txt}</text>'
def support(V, P, up=True):
    x, y = V.p(P); s = 1 if up else -1
    return f'<path d="M{x:.1f},{y:.1f} L{x-6:.1f},{y+11*s:.1f} L{x+6:.1f},{y+11*s:.1f} Z" fill="#000"/>'
def cog(V, P):
    x, y = V.p(P); rr = 7
    return (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr}" fill="#fff" stroke="#000" stroke-width="1.2"/>'
            f'<path d="M{x:.1f},{y-rr:.1f} A{rr},{rr} 0 0 1 {x+rr:.1f},{y:.1f} L{x:.1f},{y:.1f} Z" fill="#000"/>'
            f'<path d="M{x:.1f},{y+rr:.1f} A{rr},{rr} 0 0 1 {x-rr:.1f},{y:.1f} L{x:.1f},{y:.1f} Z" fill="#000"/>')
def overlay(V, shape):
    vp, hp, bb = render_lib.hlr(shape, V.N, V.Vx)
    return (f'<g transform="translate({V.ox:.2f},{V.oy:.2f}) scale({V.scale},{-V.scale})" fill="none" stroke="#000" stroke-width="{1/V.scale:.4f}" stroke-dasharray="{4/V.scale:.3f},{2/V.scale:.3f}">'
            + ''.join(f'<path d="{q}"/>' for q in vp+hp) + '</g>')

def main(OUT):
    os.makedirs(OUT, exist_ok=True)
    p = schema.load(); g, d, r = build(p); res = report.run(p)
    place = lambda w: w.translate((g.DX, 0, g.DZ))
    dk = ["spiders", "teeth", "tscrews", "spacers", "sscrews", "bearings", "stubs", "flange", "mfix", "mrot", "driver"]
    drum_local = [w for k in dk for w in L(d[k])]
    drum_placed = [place(w) for w in drum_local]
    inner = [r["frame"], r["bottom"], r["roof"], *r["guards"], *r["hubs"], *r["tyres"], *r["n20"], r["battery"], r["rx"], r["esc"], r["switch"], *r["skids"]] + drum_placed
    robot = comp(inner + [r["top"]]); robot_open = comp(inner)
    XMIN = -p.tetto_sp; XMAX = g.DX + g.R_TIP; CW = g.GY0 + max(p.prot_dav_t, p.prot_die_t); H = 2*g.AZ
    LEN = XMAX - XMIN

    # ---------- TAV 1 ----------
    sc = min(3.7, 300/LEN)
    F = View(robot, *VIEWS["front"], 350, 255, sc); S = View(robot, *VIEWS["side"], 1040, 255, sc)
    P_ = View(robot, *VIEWS["plan"], 350, 735, sc); I = View(robot, *iso_dir((1.5, -1.0, 0.95)), 830, 670, sc*0.8, hidden=False)
    body = F.svg()+S.svg()+P_.svg()+I.svg()
    body += qlabel(30, 40, "Vista frontale")+qlabel(720, 40, "Vista laterale (da sinistra)")+qlabel(30, 515, "Pianta")+qlabel(720, 515, "Assonometria isometrica")
    cx, cy = S.p((g.DX, 0, g.DZ))
    body += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{g.R_TIP*sc:.1f}" fill="none" stroke="#444" stroke-width="0.6" stroke-dasharray="10,3,2,3"/>'
    body += ground(S, (XMIN-8, 0, 0), (XMAX+8, 0, 0), False, "suolo") + ground(S, (XMIN-8, 0, H), (XMAX+8, 0, H), True, "suolo da capovolto", True)
    for xx in (g.AX, g.SKX): body += support(S, (xx, -CW, 0), True) + support(S, (xx, -CW, H), False)
    CG = res["cg"]; body += cog(S, (CG[0], -CW, CG[2]))
    body += dim(S, (g.AX, -CW, 0), (g.SKX, -CW, 0), 58, f"{g.SKX-g.AX:.0f} fra ruota e pattino")
    body += dim(S, (g.AX, -CW, H), (CG[0], -CW, H), -22, f"baricentro {CG[0]-g.AX:.0f} davanti all'asse ruote")
    body += dim(S, (XMIN, -CW, 0), (XMAX, -CW, 0), 95, f"{LEN:.0f} (inviluppo punte)")
    body += dim(S, (XMAX, -CW, 0), (XMAX, -CW, H), 30, f"{H:.0f}", horizontal=False)
    body += dim(F, (0, -CW, 0), (0, CW, 0), 38, f"{2*CW:.0f}") + dim(F, (0, CW, 0), (0, CW, H), 30, f"{H:.0f}", horizontal=False)
    body += dim(F, (0, CW, g.Z0), (0, CW, g.Z1), 75, f"corpo {p.corpo_h:.0f}", horizontal=False)
    body += ground(F, (0, -CW-8, 0), (0, CW+8, 0), False, "")
    for yy in (-(g.WY0+g.WY1)/2, -(g.RAIL1+1.5), g.RAIL1+1.5, (g.WY0+g.WY1)/2): body += support(F, (0, yy, 0), True)
    body += dim(P_, (0, -CW, 0), (0, CW, 0), -40, f"{2*CW:.0f}") + dim(P_, (XMIN, -CW, 0), (XMAX, -CW, 0), -40, f"{LEN:.0f}", horizontal=False)
    for pp, n, dx, dy in [((10, -g.RAIL1, g.Z1-0.9), 1, -120, 90), ((30, 0, g.Z1+p.pannello_t), 2, 90, -45), ((g.DX+20, 0, g.DZ+20), 3, 40, -110),
                          ((g.DX, 0, g.DZ+g.R_TIP-1), 4, 110, -40), ((g.AX+10, -(g.WY0+g.WY1)/2, H), 5, -40, -80), ((g.SKX, -g.RAIL1-1.5, g.SKR), 13, -60, 90),
                          ((XMIN, -g.GY0, g.AZ), 24, -50, 130)]:
        body += label(I, pp, n, dx, dy)
    leg1 = [(1, "Telaio a nervature, nylon PA12 MJF: longheroni + bracci a T"), (2, "Pannello superiore (sostituibile)"),
            (3, f"Drum a crociere in {'titanio' if p.crociera_mat == 'Ti' else 'alluminio'}, Ø{2*g.R_TIP:.0f} alle punte"),
            (4, "4 denti Hardox reversibili in coda di rondine"), (5, f"Ruote Ø{p.ruota_d:.0f}: mozzo nylon + pneumatico TPU"),
            (13, "Pattini MR83ZZ sotto l'asse del drum (x4)"), (24, "Paraurti a tetto: sul dorso non sta in equilibrio"),
            ("▲", "Appoggi: 2 ruote + 2 pattini, anche da capovolto")]
    open(f'{OUT}/tav1.svg', 'w').write(sheet("Antweight drum — v8", f"Ingombro {LEN:.0f} x {2*CW:.0f} x {H:.0f} mm, {fmt(res['tot'])} g. Proiezione europea.", body, leg1, "Tav. 1/5"))

    # ---------- TAV 2: interno ----------
    I2 = View(robot_open, *iso_dir((1.2, -1.0, 1.9)), 600, 470, 6.0*min(1, 300/LEN/3.7*1.05), hidden=False)
    body = I2.svg()+qlabel(30, 40, "Assonometria isometrica, pannello superiore rimosso")
    for pp, n, dx, dy in [((10, -g.RAIL1, g.Z1-0.9), 1, -120, 90), ((g.DX+10, 0, g.DZ+g.R_TIP-4), 3, 160, -10), ((g.AX, -(g.WY0+g.WY1)/2, H), 5, -150, -30),
                          ((g.AX, 12, g.AZ+6), 6, -250, -250), ((8, 10, g.AZ+13.5), 9, -60, -170), ((g.XR*0.38+4, 6, g.Z1-2), 10, 40, -190),
                          ((g.XR-4.5, 0, g.AZ+6), 11, 260, -60), ((7, 19, g.Z1), 12, -140, -60), ((g.SKX, -g.RAIL1-1.5, H-g.SKR), 13, -110, -70),
                          ((XMIN, -g.GY0, g.AZ), 24, -90, 160)]:
        body += label(I2, pp, n, dx, dy)
    leg2 = [(1, "Telaio: longheroni a doppia T + 3 nervature trasversali"), (3, "Gruppo drum (tav. 3)"), (5, "Ruota dietro la protezione laterale"),
            (6, "Motoriduttore N20 12 V nella culla del longherone (x2)"), (9, "Batteria LiPo 4S 180 mAh, in piedi"),
            (10, "Ricevitore con regolatori trazione (Malenki-HV)"), (11, "Regolatore arma AM32 bidirezionale"),
            (12, "Interruttore / safety link + LED"), (13, "Pattini MR83ZZ (x4)"), (24, "Paraurti a tetto")]
    open(f'{OUT}/tav2.svg', 'w').write(sheet("Antweight drum v8 — interno", "Pannello superiore rimosso.", body, leg2, "Tav. 2/5", quad=False))

    # ---------- TAV 3: drum ----------
    drum_c = comp(drum_local + [d["wires"]])
    sc3 = 6.2*28/max(g.R_TIP, 28)
    F3 = View(drum_c, *VIEWS["front"], 350, 255, sc3); S3 = View(drum_c, *VIEWS["side"], 1040, 255, sc3); P3 = View(drum_c, *VIEWS["plan"], 350, 735, sc3)
    ex = []
    def mv(k, dy, dx=0, dz=0):
        for w in L(d[k]): ex.append(w.translate((dx, dy, dz)))
    YS = g.YS
    ex += [d["stubs"][0].translate((0, -40, 0)), d["stubs"][1].translate((0, 40, 0)), d["flange"].translate((0, -24, 0)),
           d["mfix"].translate((0, -12, 0)), d["mrot"], d["driver"].translate((0, 6, 0))]
    for w in d["bearings"][:3]: ex.append(w.translate((0, -30, 0)))
    for w in d["bearings"][3:]: ex.append(w.translate((0, 30, 0)))
    ex += [d["spiders"][0].translate((0, -18, 0)), d["spiders"][1].translate((0, 18, 0))]
    for i, (a, yc) in enumerate(((0, -YS), (180, -YS), (90, YS), (270, YS))):
        ca, sa = math.cos(math.radians(a)), -math.sin(math.radians(a)); dy = -18 if yc < 0 else 18
        ex.append(d["teeth"][i].translate((0, dy+(-10 if yc < 0 else 10), 0)))
        ex.append(d["tscrews"][i].translate((0, dy+(-20 if yc < 0 else 20), 0)))
    for w in d["spacers"]: ex.append(w)
    for w in d["sscrews"]: ex.append(w.translate((0, 26, 0)))
    EXC = comp(ex)
    I3 = View(EXC, *iso_dir((1.0, -1.1, 0.8)), 830, 650, 3.3, hidden=False)
    body = F3.svg()+S3.svg()+P3.svg()+I3.svg()
    body += qlabel(30, 40, "Vista frontale")+qlabel(720, 40, "Vista laterale: 4 denti a 90°")+qlabel(30, 515, "Pianta")+qlabel(720, 515, "Esploso isometrico: i denti si sfilano di lato")
    body += dim(F3, (0, -YS, g.R_TIP), (0, YS, g.R_TIP), -40, f"{2*YS:.0f} fra le crociere")
    body += dim(F3, (0, -(g.ARM_IN+g.ARM_T)-1.5, -g.R_TIP), (0, g.ARM_IN+g.ARM_T+1.5, -g.R_TIP), 40, f"{2*(g.ARM_IN+g.ARM_T)+3:.0f} fra le teste dei perni")
    body += dim(S3, (-g.R_TIP, 0, -g.R_TIP), (-g.R_TIP, 0, g.R_TIP), -30, f"Ø{2*g.R_TIP:.0f}", horizontal=False)
    cx, cy = S3.p((0, 0, 0)); rr = (g.R_TIP+5)*sc3
    for a0, a1, sw in ((-30, 30, 0), (150, 210, 0)):
        A0, A1 = math.radians(a0), math.radians(a1)
        body += f'<path d="M{cx+rr*math.cos(A0):.1f},{cy-rr*math.sin(A0):.1f} A{rr:.1f},{rr:.1f} 0 0 {sw} {cx+rr*math.cos(A1):.1f},{cy-rr*math.sin(A1):.1f}" fill="none" stroke="#000" stroke-width="1.0" marker-start="url(#a)" marker-end="url(#a)"/>'
    body += f'<text x="{cx+rr+10:.1f}" y="{cy+4:.1f}" font-size="11" {FONT}>gira nei due versi</text>'
    for pp, n, dx, dy in [((0, YS, g.R_TIP-1), 4, 80, -30), ((0, -YS, 10), 15, -110, -90), ((0, 0, 14.8), 16, 70, -80)]:
        body += label(F3, pp, n, dx, dy)
    for pp, n, dx, dy in [((0, 0, g.R_TIP-1), 4, 80, -20), ((g.R_TIP-p.dente_h/2, 0, 0), 4, 60, 60), ((g.US+1.25, 0, 0), 17, 70, -60)]:
        body += label(S3, pp, n, dx, dy)
    body += overlay(I3, d["wires"].val())
    leg3 = [(4, f"Denti Hardox {p.dente_w:.0f}x{p.dente_a:.0f}, {fmt(res['m_dente'],2)} g, due facce d'attacco"),
            (15, f"Crociere piane da lastra {fmt(p.crociera_t)} mm ({'titanio' if p.crociera_mat == 'Ti' else 'Al 7075'}), uguali"),
            (16, "4 distanziali Al Ø3,4 filettati + 8 viti M2x6, da fuori"), (17, "Coda di rondine + vite M2 assiale del dente"),
            (18, "Cuscinetto MR106ZZ nella crociera (x2)"), (19, "Perno cavo fisso Ø6, uguale sui due lati"),
            (7, "Motore BE1806 2700KV, statore su flangia Al"), (22, "Fili nel perno sinistro (tratteggio)")]
    open(f'{OUT}/tav3.svg', 'w').write(sheet("Drum v8 — crociere piane", "Ogni crociera ha 2 denti opposti: bilanciato da fermo e in rotazione.", body, leg3, "Tav. 3/5"))

    # ---------- TAV 4: telaio + scocca ----------
    def mvv(w, v): return [x.translate(v) for x in L(w)]
    exs = (L(r["frame"]) + mvv(r["top"], (0, 0, 28)) + mvv(r["bottom"], (0, 0, -28)) + mvv(r["roof"], (-24, 0, 0))
           + mvv(r["guards"][0], (0, 26, 0)) + mvv(r["guards"][1], (0, -26, 0)) + mvv(r["hubs"][0], (0, 14, 0)) + mvv(r["tyres"][0], (0, 14, 0))
           + mvv(r["hubs"][1], (0, -14, 0)) + mvv(r["tyres"][1], (0, -14, 0)))
    I4 = View(comp(exs), *iso_dir((1.3, -1.0, 1.0)), 640, 450, 4.2, hidden=False)
    body = I4.svg() + qlabel(30, 40, "Esploso del telaio e della scocca: ogni pannello si smonta e si cambia da solo")
    for pp, n, dx, dy in [((10, -g.RAIL1, g.Z1-0.9), 1, -150, -150), ((g.XR*0.8, g.RAIL1*0.6, g.Z1+28), 2, 60, -120),
                          ((g.XR-1, g.RAIL1*0.8, g.Z0-28), 23, 80, 110), ((-24-p.tetto_sp, -g.GY0, g.AZ), 24, -120, 40),
                          ((g.AX+10, -g.GY0-26-p.prot_die_t, g.AZ+8), 25, -100, 160), ((g.AX, g.WY0+14+5.5, g.AZ), 26, 150, -230),
                          ((g.AX, -g.WY1-14+3, H), 27, -150, -100), ((g.XR-1, 10, g.Z1-1.5), 28, 200, -200)]:
        body += label(I4, pp, n, dx, dy)
    leg4 = [(1, f"Telaio PA12: longheroni a doppia T, ali {fmt(p.ala_t)}, anima {fmt(p.anima_t)}"), (28, "3 nervature trasversali a cornice"),
            (2, f"Pannello superiore {fmt(p.pannello_t)} mm con costole, 4 viti M2"), (23, f"Pannello inferiore {fmt(p.pannello_t)} mm, 4 viti M2"),
            (24, f"Paraurti a tetto {fmt(p.tetto_t)} mm, spigolo sporgente {fmt(p.tetto_sp)} mm"),
            (25, f"Protezioni ruota: {fmt(p.prot_dav_t)} davanti, grata esagonale {fmt(p.prot_die_t)} dietro"),
            (26, "Mozzo ruota nylon PA12 a 5 razze"), (27, f"Pneumatico TPU 95A {fmt(p.pneu_t)} mm")]
    open(f'{OUT}/tav4.svg', 'w').write(sheet("v8 — telaio e scocca modulare", "Viti M2 in titanio. Destra e sinistra intercambiabili.", body, leg4, "Tav. 4/5", quad=False))

    # ---------- TAV 5: dati ----------
    open(f'{OUT}/tav5.svg', 'w').write(data_sheet(p, res))
    json.dump(res, open(f'{OUT}/report.json', 'w'), indent=1, ensure_ascii=False)
    return res

def data_sheet(p, res):
    W, H = 1400, 990; BW = 'font-weight="bold"'; F = FONT
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#fff"/>',
           f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="none" stroke="#000" stroke-width="1.5"/>']
    def table(x, y, title, cols, rows, widths, right, total=None, note=None, rh=17, fs=10.3):
        o = [f'<text x="{x}" y="{y}" font-size="13.5" {BW} {F}>{title}</text>']; y += 8; tw = sum(widths)
        def cells(vals, yy, bold):
            cx = x; s = ''
            for c, (v, wd) in enumerate(zip(vals, widths)):
                a = "end" if c in right else "start"; tx = cx+wd-5 if a == "end" else cx+5
                s += f'<text x="{tx}" y="{yy+12.3}" font-size="{fs}" {BW if bold else ""} text-anchor="{a}" {F}>{v}</text>'; cx += wd
            return s
        o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{rh}" fill="#eee" stroke="#000" stroke-width="0.6"/>' + cells(cols, y, True)); y += rh
        for i, rr in enumerate(rows+([total] if total else [])):
            b = total is not None and i == len(rows)
            o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{rh}" fill="{"#f4f4f4" if b else "#fff"}" stroke="#000" stroke-width="0.4"/>' + cells(rr, y, b)); y += rh
        for j, line in enumerate(note or []):
            o.append(f'<text x="{x}" y="{y+14+13*j}" font-size="10" font-style="italic" {F}>{line}</text>')
        return "".join(o), y+14+13*len(note or [])
    rows = [[r["nome"], r["mat"], fmt(r["vol"], 3), fmt(r["rho"], 2), fmt(r["m"], 2)] for r in res["rows"]]
    t, y = table(25, 36, "A. Pezzi disegnati: massa = volume del modello x densità", ["Pezzo", "Materiale", "Vol. (cm³)", "ρ (g/cm³)", "Massa (g)"],
                 rows, [255, 92, 72, 66, 70], (2, 3, 4), ["Totale pezzi disegnati", "", "", "", fmt(res["tot_mod"])],
                 ["Densità: PA12 1,01 (HP MJF, scheda Proto3000, ASTM D792); TPU 95A 1,22 (scheda Ultimaker);",
                  "titanio Ti-6Al-4V 4,43 (AZoM: 4,43-4,51); Al 7075 2,81; acciaio e Hardox 7,85."])
    out.append(t)
    t, y = table(25, y+12, "B. Pezzi comprati (valori nel file parametri)", ["Pezzo", "Massa (g)"], [[b["nome"], fmt(b["m"])] for b in res["bought"]],
                 [400, 155], (1,), ["Totale pezzi comprati", fmt(res["tot_b"])],
                 ["Da scheda: motore Quanum BE1806 21 g, N20 Pololu 9,5 g l'uno, LiPo Palm Power 4S 180 mAh 21 g,",
                  "Repeat Micro AM32 5 g, MR106ZZ 0,7 g l'uno. Stimati: ricevitore, interruttore, fili (10 g)."])
    out.append(t)
    t, y = table(25, y+12, "C. Bilancio", ["Voce", "Massa (g)"], [["Pezzi disegnati", fmt(res["tot_mod"])], ["Pezzi comprati", fmt(res["tot_b"])],
                 ["Limite", fmt(res["limite"])]], [400, 155], (1,), ["Totale robot", fmt(res["tot"])], [f"Margine: {fmt(res['margine'])} g."])
    out.append(t)
    perf = [["Giri a regime", f"{res['rpm']:,.0f} al min".replace(',', '.')], ["Limite cuscinetti", f"{res['rpm_lim']:,.0f} al min".replace(',', '.')],
            ["Velocità delle punte", f"{res['v_kmh']:.0f} km/h"], ["Inerzia della parte rotante", f"{fmt(res['I']*1e6, 2)} x 10⁻⁶ kg·m²"],
            ["Energia immagazzinata", f"{res['E']:.0f} J"], ["Energia che arriva su un robot da 150 g", f"{res['Eu']:.0f} J"],
            ["Tempo per arrivare a regime", f"≈ {fmt(res['t_spin'])} s"], ["Massa di un dente", f"{fmt(res['m_dente'], 2)} g"],
            ["Forza centrifuga su un dente", f"{res['Fc']:.0f} N (sulla coda di rondine)"],
            ["Perforazione PLA 0° / 30° / 45°", " / ".join(fmt(v) for v in res["pla"]) + " mm"],
            ["Perforazione vetroresina 0° / 30° / 45°", " / ".join(fmt(v) for v in res["gfr"]) + " mm"],
            ["Baricentro (x, z)", f"{fmt(res['cg'][0])}, {fmt(res['cg'][2])} mm"], ["Ingombro", " x ".join(f"{v:.0f}" for v in res["ingombro"]) + " mm"]]
    t, y2 = table(735, 36, "D. Prestazioni e dati", ["Dato", "Valore"], perf, [300, 330], ())
    out.append(t)
    notes = ["Drum a crociere: 2 crociere piane uguali tagliate da lastra, ruotate di 90°, unite da 4 distanziali in Al (uno per razza).",
             "Ogni crociera porta il suo cuscinetto MR106ZZ e 2 denti opposti: ogni coppia si bilancia da sola.",
             "Denti: blocchetti Hardox simmetrici (due facce d'attacco), si infilano di lato su una coda di rondine",
             "che regge la forza centrifuga; una vite M2 assiale, avvitata da fuori, li blocca. Si cambiano a drum montato.",
             "Il regolatore AM32 è bidirezionale: il drum gira anche al contrario quando il robot è capovolto.",
             "", "Paraurti posteriore a tetto: lo spigolo è a metà altezza, sul dorso il robot cade da una parte o dall'altra.",
             "Grate esagonali al posto delle finestre nelle protezioni ruota.",
             "Tutte le misure stanno nel file v8/params.json e si cambiano dall'interfaccia (customizer.py)."]
    out.append(f'<text x="735" y="{y2+20}" font-size="13.5" {BW} {F}>Note</text>')
    for i, n in enumerate(notes): out.append(f'<text x="735" y="{y2+40+14*i}" font-size="10.5" {F}>{n}</text>')
    out.append(f'<text x="{W-30}" y="{H-25}" font-size="12" text-anchor="end" {F}>Antweight drum v8 — pesi e prestazioni · Tav. 5/5</text></svg>')
    return "".join(out)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out")
    res = main(out); print("ok", round(res["tot"], 1), "g")
