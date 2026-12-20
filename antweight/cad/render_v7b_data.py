# Tav. 5/5 del bozzetto v7b: pesi da volume x densità + componenti comprati + prestazioni. Uso: python3 render_v7b_data.py <uscita>
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else '../sketches/v7'
import model_v7b as B
from model_v7 import vol, Iy
d, r = B.parts()
R = {k: v[0] for k, v in B.RHO.items()}
def fmt(x, n=1): return f"{x:.{n}f}".replace('.', ',')
mod = [  # (pezzo, materiale, oggetto)
    ("Telaio: longheroni, bracci a T, nervature", "PA12", r["frame"]),
    ("Pannello superiore", "PA12", r["top"]), ("Pannello inferiore", "PA12", r["bottom"]),
    ("Paraurti posteriore", "PA12", r["rear"]), ("2 protezioni ruota", "PA12", r["guards"]),
    ("2 mozzi ruota", "PA12", r["hubs"]), ("2 pneumatici", "TPU", r["tyres"]),
    ("20 viti M2 dei pannelli", "Ti", r["screws"]), ("4 pattini MR63ZZ (modello semplificato)", "St", r["skids"]),
    ("Gabbia del drum", "Ti", d["frame"]), ("4 impattori", "St", d["impactors"]), ("4 viti M2 degli impattori", "St", d["screws"]),
    ("2 perni cavi Ø6", "Ti", [d["stub_l"], d["stub_r"]]), ("Flangia del motore", "Al", d["flange"]), ("Trascinatore", "Ti", d["driver"])]
rows = []; tot_mod = 0
for name, mat, w in mod:
    V = vol(w); m = V*R[mat]; tot_mod += m
    rows.append([name, {"PA12": "nylon PA12", "TPU": "TPU 95A", "Ti": "titanio gr. 5", "St": "acciaio", "Al": "Al 7075"}[mat], fmt(V/1000, 3), fmt(R[mat]*1000, 2), fmt(m, 2)])
bought = [("Motore Quanum BE1806 2700KV, 3-4S", 21.0, "scheda HobbyKing"),
          ("2 motoriduttori N20 (micro metal gearmotor)", 19.0, "scheda Pololu, 9,5 g l'uno"),
          ("LiPo Palm Power 4S 180 mAh, 31x15x27", 21.0, "scheda Palm Beach Bots"),
          ("Regolatore arma Repeat Micro AM32, 25 A", 5.0, "scheda Palm Beach Bots"),
          ("2 cuscinetti MR106ZZ 6x10x3", 1.4, "scheda LILY, 0,7 g l'uno"),
          ("Ricevitore + regolatori Malenki-HV", 3.5, "STIMA: peso non pubblicato"),
          ("Interruttore + LED", 2.0, "STIMA"),
          ("Fili 26 AWG, connettori, 2 viti M3 + 4 M2 del drum", 4.5, "STIMA")]
tot_b = sum(b[1] for b in bought); tot = tot_mod+tot_b
print("modellati", round(tot_mod, 2), "comprati", tot_b, "totale", round(tot, 2))

# prestazioni con 2700KV
rpm = 16.8*2700*0.85; w = rpm*2*math.pi/60; rt = 0.028
I = Iy(d["frame"], R["Ti"]) + Iy(d["impactors"], R["St"]) + Iy(d["screws"], R["St"]) + Iy(d["driver"], R["Ti"]) + 6.1e-7
E = 0.5*I*w*w; me = I/rt**2; mu = me*0.15/(me+0.15); Eu = 0.5*mu*(w*rt)**2
def t(tau): return math.sqrt(2*Eu/(tau*0.024))*1000
Kt = 60/(2*math.pi*2700); tsp = 2*I*w/(Kt*18)
Fc = vol(d["impactors"][0])*R["St"]*1e-3*w*w*0.0244
print("I", I, "E", E, "Eu", Eu, "spin", tsp, "Fc", Fc, rpm)

W, H = 1400, 990
F = 'font-family="DejaVu Sans, Arial, sans-serif"'; BW = 'font-weight="bold"'
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#fff"/>',
       f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="none" stroke="#000" stroke-width="1.5"/>']
def table(x, y, title, cols, rows, widths, right, total=None, note=None, rh=17.5, fs=10.5):
    o = [f'<text x="{x}" y="{y}" font-size="13.5" {BW} {F}>{title}</text>']; y += 8; tw = sum(widths)
    o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{rh}" fill="#eee" stroke="#000" stroke-width="0.6"/>')
    def cells(vals, yy, bold):
        cx = x; s = ''
        for c, (v, wd) in enumerate(zip(vals, widths)):
            a = "end" if c in right else "start"; tx = cx+wd-5 if a == "end" else cx+5
            s += f'<text x="{tx}" y="{yy+12.5}" font-size="{fs}" {BW if bold else ""} text-anchor="{a}" {F}>{v}</text>'; cx += wd
        return s
    o.append(cells(cols, y, True)); y += rh
    for i, rr in enumerate(rows+([total] if total else [])):
        b = total is not None and i == len(rows)
        o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{rh}" fill="{"#f4f4f4" if b else "#fff"}" stroke="#000" stroke-width="0.4"/>')
        o.append(cells(rr, y, b)); y += rh
    for j, line in enumerate(note or []):
        o.append(f'<text x="{x}" y="{y+15+13*j}" font-size="10" font-style="italic" {F}>{line}</text>')
    return "".join(o), y+15+13*len(note or [])
t1, y = table(25, 38, "A. Pezzi disegnati: massa = volume del modello x densità", ["Pezzo", "Materiale", "Vol. (cm³)", "ρ (g/cm³)", "Massa (g)"], rows,
              [255, 95, 72, 68, 72], (2, 3, 4), ["Totale pezzi disegnati", "", "", "", fmt(tot_mod, 1)],
              ["Densità: PA12 1,01 (HP MJF, scheda Proto3000, ASTM D792); TPU 95A 1,22 (scheda Ultimaker);",
               "titanio Ti-6Al-4V 4,43 (AZoM: 4,43-4,51); Al 7075 2,81; acciaio 7,85. Viti M2 dei pannelli in titanio."])
out.append(t1)
t2, y = table(25, y+14, "B. Pezzi comprati: masse da scheda tecnica", ["Pezzo", "Massa (g)", "Fonte"], [[a, fmt(b), c] for a, b, c in bought],
              [300, 72, 190], (1,), ["Totale pezzi comprati", fmt(tot_b), "di cui 10 g stimati"])
out.append(t2)
over = tot-149.5
t3, y = table(25, y+14, "C. Bilancio", ["Voce", "Massa (g)"], [["Pezzi disegnati", fmt(tot_mod)], ["Pezzi comprati", fmt(tot_b)], ["Limite (150 g meno 0,5 di tolleranza bilancia)", "149,5"]],
              [470, 92], (1,), ["Totale robot", fmt(tot)],
              [f"Margine: {fmt(-over)} g. Se le stime (ricevitore, interruttore, fili) vanno male, si alleggerisce la batteria per ultima.",
               "LiPo 4S più piccola solo se serve: la 180 mAh tiene corrente di spunto per l'arma."])
out.append(t3)
perf = [["Motore", "BE1806 2700KV, 21 g"], ["Giri a regime (16,8 V, 85%)", f"{rpm:,.0f} al min".replace(',', '.')],
        ["Limite cuscinetti MR106ZZ", "45.000 al min (margine 17%)"],
        ["Velocità delle punte (raggio 28)", f"{w*rt:.0f} m/s = {w*rt*3.6:.0f} km/h"],
        ["Inerzia della parte rotante", f"{I*1e6:.2f} x 10⁻⁶ kg·m²".replace('.', ',')],
        ["Energia immagazzinata", f"{E:.0f} J"], ["Energia che arriva su un robot da 150 g", f"{Eu:.0f} J"],
        ["Tempo per arrivare a regime (18 A)", f"≈ {tsp:.1f} s".replace('.', ',')],
        ["Forza centrifuga su un impattore", f"{Fc:.0f} N (vite M2 12.9: ~2 kN)"],
        ["Perforazione PLA 0° / 30° / 45°", f"{fmt(t(35e6))} / {fmt(t(35e6)*.75)} / {fmt(t(35e6)*.5)} mm"],
        ["Perforazione vetroresina 0° / 30° / 45°", f"{fmt(t(120e6))} / {fmt(t(120e6)*.75)} / {fmt(t(120e6)*.5)} mm"]]
t4, y2 = table(735, 38, "D. Prestazioni del drum (LiPo 4S carica)", ["Dato", "Valore"], perf, [300, 330], ())
out.append(t4)
notes = ["Rispetto al v7: il motore di riferimento ora è un 1806 reale da 2700KV (3-4S, 21 g, scheda HobbyKing).",
         "Un 3000KV in taglia 1806 con scheda verificata non l'ho trovato: 2700KV dà 407 km/h invece di 452,",
         "e lascia margine ai cuscinetti MR106ZZ (45.000 giri da scheda).",
         "",
         "Telaio a nervature: longheroni a doppia T (ali 1,8, anima 1,2) che diventano i bracci a T del drum,",
         "3 nervature trasversali a cornice, culle dei riduttori ricavate nei longheroni.",
         "Spessori variabili: protezioni ruota 1,6 davanti e 1,0 dietro, paraurti 1,2 al centro e 2,4 agli spigoli,",
         "pannelli 0,8 con costole, braccio pieno solo attorno a perno e pattini.",
         "Scocca: 5 pannelli avvitati (sopra, sotto, dietro, 2 protezioni ruota), ognuno sostituibile da solo.",
         "",
         "Appoggi: 2 ruote + 2 pattini sotto l'asse del drum, 46 mm più avanti, uguali da capovolto.",
         "Baricentro 12 mm davanti all'asse delle ruote, alla stessa altezza."]
out.append(f'<text x="735" y="{y2+20}" font-size="13.5" {BW} {F}>Note</text>')
for i, g in enumerate(notes):
    out.append(f'<text x="735" y="{y2+40+14*i}" font-size="10.5" {F}>{g}</text>')
out.append(f'<text x="{W-30}" y="{H-25}" font-size="12" text-anchor="end" {F}>Antweight drum v7b — pesi e prestazioni · Tav. 5/5</text></svg>')
open(f'{OUT}/tav5.svg', 'w').write("".join(out)); print("tav5")
