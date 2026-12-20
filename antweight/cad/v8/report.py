# Masse (volume x densità), inerzia, baricentro e prestazioni. Uso: python3 report.py  -> stampa e scrive out/report.json
import sys, os, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import schema
from model import build, RHO, RHO_SRC, L, DRUM_MAT, CHASSIS_MAT, ROTATING
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp

def props(ws):
    V = 0; Iax = 0; mx = my = mz = 0
    for w in L(ws):
        gp = GProp_GProps(); BRepGProp.VolumeProperties_s(w.val().wrapped, gp)
        v = gp.Mass(); c = gp.CentreOfMass(); m = gp.MatrixOfInertia()
        V += v; mx += v*c.X(); my += v*c.Y(); mz += v*c.Z()
        Iax += m.Value(2, 2) + v*(c.X()**2 + c.Z()**2)
    return V, Iax, ((mx/V, my/V, mz/V) if V else (0, 0, 0))

NAMES = {"frame": "Telaio: longheroni, bracci a T, nervature", "top": "Pannello superiore", "bottom": "Pannello inferiore",
         "roof": "Paraurti posteriore a tetto", "guards": "2 protezioni ruota (grata esagonale)", "hubs": "2 mozzi ruota",
         "tyres": "2 pneumatici", "pscrews": "16 viti M2 dei pannelli",
         "spiders": "2 crociere del drum", "teeth": "4 denti", "tscrews": "4 viti M2 dei denti", "spacers": "4 distanziali",
         "sscrews": "8 viti M2x6 dei distanziali", "stubs": "2 perni cavi Ø6", "flange": "Flangia del motore", "driver": "Trascinatore"}
MATN = {"PA12": "nylon PA12", "TPU": "TPU 95A", "Ti": "titanio gr. 5", "Al": "Al 7075", "St": "acciaio"}

def run(p=None):
    p = p or schema.load()
    g, d, r = build(p)
    rows = []; tot_mod = 0; Irot = 0; cg = [0, 0, 0]; mcg = 0
    DX, DZ = g.DX, g.DZ
    for k, mat in CHASSIS_MAT.items():
        V, _, c = props(r[k]); m = V*RHO[mat]; tot_mod += m
        rows.append(dict(k=k, nome=NAMES[k], mat=MATN[mat], vol=V/1000, rho=RHO[mat]*1000, m=m))
        cg = [cg[i]+m*c[i] for i in range(3)]; mcg += m
    for k, mat in DRUM_MAT.items():
        mat = mat or p.crociera_mat
        V, I, c = props(d[k]); m = V*RHO[mat]; tot_mod += m
        rows.append(dict(k=k, nome=NAMES[k], mat=MATN[mat], vol=V/1000, rho=RHO[mat]*1000, m=m))
        if k in ROTATING: Irot += I*RHO[mat]*1e-9
        cg = [cg[0]+m*(c[0]+DX), cg[1]+m*c[1], cg[2]+m*(c[2]+DZ)]; mcg += m
    Irot += 6.1e-7   # campana + magneti del 1806 (stima: 6,5 g a r medio 9,7 mm)
    bought = [("Motore arma (scheda)", p.motore_g, (DX, 0, DZ)), ("2 motoriduttori N20", p.n20_g, (g.AX, 0, g.AZ)),
              ("Batteria LiPo", p.lipo_g, (9.5, 0, g.AZ)), ("Regolatore arma", p.esc_g, (g.XR-4.5, 0, g.AZ)),
              ("2 cuscinetti MR106ZZ", p.cusc_g, (DX, 0, DZ)), ("4 pattini MR83ZZ", p.pattini_g, (g.SKX, 0, g.AZ)), ("Ricevitore + regolatori", p.rx_g, (g.XR*0.38+4, 0, g.AZ)),
              ("Interruttore + LED", p.sw_g, (7, 19, g.Z1-5)), ("Fili, connettori, viteria drum", p.fili_g, (g.XR*0.6, 0, g.AZ))]
    tot_b = 0
    for n, m, pos in bought:
        tot_b += m; cg = [cg[i]+m*pos[i] for i in range(3)]; mcg += m
    tot = tot_mod + tot_b
    cg = [c/mcg for c in cg]
    # prestazioni
    V = 4.2*p.celle; rpm = V*p.kv*p.eta; w = rpm*2*math.pi/60; rt = g.R_TIP/1000
    E = 0.5*Irot*w*w; me = Irot/rt**2; mu = me*0.15/(me+0.15); Eu = 0.5*mu*(w*rt)**2
    Kt = 60/(2*math.pi*p.kv); tsp = 2*Irot*w/(Kt*p.i_max)
    t_m = props(d["teeth"][0]); mt = t_m[0]*RHO["St"]*1e-3; rc = math.hypot(t_m[2][0], t_m[2][2])/1000
    Fc = mt*w*w*rc
    perf = lambda tau: math.sqrt(2*Eu/(tau*0.024))*1000
    res = dict(rows=rows, bought=[dict(nome=n, m=m) for n, m, _ in bought], tot_mod=tot_mod, tot_b=tot_b, tot=tot, limite=p.limite_g,
               margine=p.limite_g-tot, cg=cg, AX=g.AX, SKX=g.SKX, ingombro=[g.DX+g.R_TIP+p.tetto_sp, 2*(g.GY0+max(p.prot_dav_t, p.prot_die_t)), 2*g.AZ],
               rpm=rpm, rpm_lim=p.rpm_cusc, v_kmh=w*rt*3.6, I=Irot, E=E, Eu=Eu, t_spin=tsp, Fc=Fc, m_dente=mt*1000,
               pla=[perf(35e6)*k for k in (1, .75, .5)], gfr=[perf(120e6)*k for k in (1, .75, .5)], rho_src=RHO_SRC)
    return res

if __name__ == "__main__":
    res = run()
    os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
    json.dump(res, open(os.path.join(HERE, "out", "report.json"), "w"), indent=1, ensure_ascii=False)
    for rr in res["rows"]: print(f'{rr["nome"]:45s} {rr["mat"]:13s} {rr["vol"]:7.3f} cm3 {rr["m"]:6.2f} g')
    print("modellati %.1f  comprati %.1f  totale %.1f  margine %.1f" % (res["tot_mod"], res["tot_b"], res["tot"], res["margine"]))
    print("CG", [round(c, 1) for c in res["cg"]], "I %.2e E %.0f J Eu %.0f J v %.0f km/h spin %.2f s Fc %.0f N dente %.2f g" % (res["I"], res["E"], res["Eu"], res["v_kmh"], res["t_spin"], res["Fc"], res["m_dente"]))
