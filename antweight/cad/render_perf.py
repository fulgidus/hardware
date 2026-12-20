W,H=1400,990
BW='font-weight="bold"'
F='font-family="DejaVu Sans, Arial, sans-serif"'
out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#fff"/>',
     f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="none" stroke="#000" stroke-width="1.5"/>']
def table(x,y,title,cols,rows,widths,total=None,note=None):
    o=[f'<text x="{x}" y="{y}" font-size="14" font-weight="bold" {F}>{title}</text>']
    y+=10; rh=19; tw=sum(widths)
    o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{rh}" fill="#eee" stroke="#000" stroke-width="0.6"/>')
    cx=x
    for c,wd in zip(cols,widths):
        anchor="end" if c.endswith("(g)") or c in ("Valore",) else "start"
        tx=cx+wd-6 if anchor=="end" else cx+6
        o.append(f'<text x="{tx}" y="{y+13.5}" font-size="11" font-weight="bold" text-anchor="{anchor}" {F}>{c}</text>'); cx+=wd
    y+=rh
    allrows=rows+([total] if total else [])
    for i,r in enumerate(allrows):
        bold = total is not None and i==len(allrows)-1
        o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{rh}" fill="{"#f4f4f4" if bold else "#fff"}" stroke="#000" stroke-width="0.4"/>')
        cx=x
        for c,(val,wd) in enumerate(zip(r,widths)):
            anchor="end" if cols[c].endswith("(g)") or cols[c]=="Valore" else "start"
            tx=cx+wd-6 if anchor=="end" else cx+6
            o.append(f'<text x="{tx}" y="{y+13.5}" font-size="11" {BW if bold else ""} text-anchor="{anchor}" {F}>{val}</text>'); cx+=wd
        y+=rh
    if note:
        for j,line in enumerate(note):
            o.append(f'<text x="{x}" y="{y+16+14*j}" font-size="10.5" font-style="italic" {F}>{line}</text>')
        y+=16+14*len(note)
    return "".join(o), y


t,y=table(30,40,"F. Quanto si può spingere la velocità (drum in titanio, raggio punte 18,5 mm)",
 ["Configurazione","Giri/min","Punte (km/h)","Energia (J)","Cosa serve"],[
 ["Attuale: 1806 2300KV, LiPo 3S","24.600","172","31","già al limite del 6703 (24.000 giri)"],
 ["1806 2300KV, LiPo 4S","32.800","229","55","cuscinetti piccoli, batteria +5 g"],
 ["Motore ~3000KV, LiPo 4S","42.800","299","93","cuscinetti piccoli, regolatore veloce"],
 ["Triplo: ~6900KV a 3S","73.900","515","276","non fattibile, vedi sotto"]],
 [260,80,95,85,300],None,
 ["La velocità massima dipende da KV x tensione: un secondo motore raddoppia la coppia (spin-up più rapido,",
  "recupera prima dopo un colpo) ma non alza i giri. In più costa circa 22 g tra motore e regolatore.",
  "Il triplo a 74.000 giri non regge: cuscinetti (il 6703ZZ è dato per 24.000 giri), regolatore (circa 517.000",
  "giri elettrici con 7 coppie polari), magneti della campana e 276 J in un robot da 150 g.",
  "Per triplicare la velocità delle punte si allunga il raggio: un disco verticale da Ø110 a 25.000 giri fa circa 520 km/h."])
out.append(t)
t,y=table(30,y+30,"G. Spessore perforabile da una placca (9 x 3 mm), stima",
 ["Configurazione","Materiale","Colpo dritto","A 30°","A 45°"],[
 ["Attuale, 3S (26 J utili)","PLA","7,9 mm","5,9 mm","3,9 mm"],
 ["","vetroresina","4,2 mm","3,2 mm","2,1 mm"],
 ["Guscio in alluminio, 3S (20 J utili)","PLA","6,9 mm","5,2 mm","3,4 mm"],
 ["","vetroresina","3,7 mm","2,8 mm","1,9 mm"],
 ["4S, ~3000KV (79 J utili)","PLA","13,7 mm","10,3 mm","6,8 mm"],
 ["","vetroresina","7,4 mm","5,5 mm","3,7 mm"],
 ["Triplo, teorico (234 J utili)","PLA","23,6 mm","17,7 mm","11,8 mm"],
 ["","vetroresina","12,7 mm","9,6 mm","6,4 mm"]],
 [260,110,110,110,110],None,
 ["Modello a tranciatura: energia = 1/2 x resistenza a taglio x perimetro del tassello (24 mm) x spessore².",
  "Resistenza a taglio: PLA 35 MPa, vetroresina (tessuto + epossidica) 120 MPa. Energia utile = quella che resta",
  "dopo lo scambio di quantità di moto con un avversario libero da 150 g.",
  "Angolo misurato dalla perpendicolare: a 30° e 45° arriva solo la componente normale della velocità (cos²)",
  "e la placca attraversa più materiale (1/cos): lo spessore scala con cos² (0,75 e 0,5).",
  "Il PLA è fragile: più che forarsi si spacca su un'area più grande. Sono ordini di grandezza, non garanzie."])
out.append(t)
out.append(f'<text x="{W-30}" y="{H-25}" font-size="12" text-anchor="end" {F}>Antweight drum — velocità e perforazione · Tav. 7/7</text>')
out.append('</svg>')
open('../sketches/tav7.svg','w').write("".join(out))
print("ok")
