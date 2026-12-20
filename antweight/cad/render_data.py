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

t,_=table(30,40,"A. Gruppo arma: masse",["Pezzo","Materiale","Massa (g)","Fonte"],[
 ["Guscio del drum","titanio grado 5","39,9","modello 3D"],
 ["3 placche d'impatto","acciaio Hardox/AR500","4,0","modello 3D"],
 ["7 viti M2.5 delle placche","acciaio","3,2","modello 3D"],
 ["Trascinatore (disco + 2 perni)","acciaio","2,5","modello 3D"],
 ["2 adattatori dei bracci","alluminio 7075","11,9","modello 3D"],
 ["2 cuscinetti a sfere 6703ZZ","acciaio","8,7","modello 3D"],
 ["6 viti M2 delle flange","acciaio","0,6","stima"],
 ["Motore brushless 1806 2300KV","","18,0","scheda DYS BE1806"]],
 [250,160,85,150],["Totale gruppo arma","","88,8","di cui 57,6 g ruotano"])
out.append(t)
t,_=table(30,300,"B. Robot completo: masse",["Pezzo","Massa (g)","Fonte"],[
 ["Gruppo arma (tabella A)","88,8","modello 3D + scheda"],
 ["Telaio + coperchio, nylon PA12","25","modello 3D"],
 ["2 motoriduttori N20","19","stima, ~9,5 g l'uno"],
 ["2 ruote in TPU a razze, Ø40","8","stima"],
 ["Ricevitore con regolatori trazione (Malenki Nano)","3,5","stima"],
 ["Regolatore (ESC) del motore arma","4","stima"],
 ["Batteria LiPo 3S 180 mAh","15","stima"],
 ["4 cuscinetti d'appoggio 685ZZ","8,4","modello 3D"],
 ["Interruttore + LED","2","stima"],
 ["Fili, connettori, viti del telaio","7","stima"]],
 [330,85,230],["Totale robot  (limite 149,5)","≈ 181","31 g di troppo"])
out.append(t)
t,_=table(30,585,"C. Piano per rientrare nel peso",["Intervento","Risparmio (g)","Effetto"],[
 ["Guscio del drum in alluminio 7075 invece del titanio","−14,6","energia da 31 a 22 J"],
 ["Cuscinetti d'appoggio MR63ZZ (3x6x2,5) invece di 685ZZ","−6,8","nessuno"],
 ["Telaio con tasche di alleggerimento","−5","da verificare nel CAD"],
 ["Batteria LiPo 3S 150 mAh","−3","meno autonomia (3 min bastano)"],
 ["Viti delle placche M2 più corte","−1,5","nessuno"]],
 [330,85,230],["Totale","−30,9","≈ 150 g"],
 ["In alternativa al guscio in alluminio: drum in titanio corto 40 mm (circa −8 g, placche più strette)."])
out.append(t)
t,y=table(730,40,"D. Motore dell'arma",["Dato","Valore"],[
 ["Modello di riferimento","DYS BE1806 2300KV"],
 ["KV (giri al minuto per volt)","2300"],
 ["Massa","18 g"],
 ["Ingombro","Ø23 x 21,5 mm"],
 ["Fissaggio statore","2 x M2 a 12 mm (+2 a 16)"],
 ["Corrente massima (da drone)","7,6 A continui"],
 ["Batteria","LiPo 2-3S"]],
 [330,300],None,
 ["Alternativa nata per i robot: FingerTech FT1806 750KV (10 A, 2-4S).",
  "A 3S fa solo 56 km/h alle punte e 3 J: troppo lenta per questo drum.",
  "Nel drum il motore non ha ventilazione: va scaldato solo a colpi, verificare in prova."])
out.append(t)
t,y=table(730,y+30,"E. Prestazioni teoriche del drum (LiPo 3S, 12,6 V)",["Dato","Valore"],[
 ["Giri a vuoto","≈ 29.000 al minuto"],
 ["Giri a regime (stima 85%)","≈ 24.600 al minuto"],
 ["Raggio alle punte delle placche","18,5 mm"],
 ["Velocità delle punte","47,7 m/s = 172 km/h"],
 ["Limite del regolamento","965 km/h: ampio margine"],
 ["Momento d'inerzia della parte rotante","9,2 x 10⁻⁶ kg·m²"],
 ["Energia immagazzinata","≈ 31 J (22 J col guscio in alluminio)"],
 ["Tempo per arrivare a regime (15 A)","≈ 0,6 s"],
 ["Forza media d'urto, energia scaricata in 5 mm","≈ 6.000 N"],
 ["Forza media d'urto, energia scaricata in 2 mm","≈ 15.000 N"]],
 [330,300],None,
 ["La forza dipende da quanto si deformano i due robot nell'urto: sono picchi teorici,",
  "nella realtà rimbalzi e colpi di striscio ne scaricano solo una parte."])
out.append(t)
gl=["ESC: regolatore elettronico di velocità del motore brushless.","KV: giri al minuto che il motore fa a vuoto per ogni volt.",
    "ZZ: cuscinetto con schermi metallici sui due lati, contro lo sporco.","685, 6703, MR63: sigle standard dei cuscinetti a sfere,",
    "  i numeri tra parentesi sono foro x diametro esterno x spessore in mm.","LiPo 3S: batteria al litio-polimero, 3 celle in serie, 12,6 V carica.",
    "PA12: nylon stampato a polvere (MJF), tenace. TPU: gomma stampabile.","Hardox / AR500: acciai antiusura temprati, si deformano senza spezzarsi.",
    "N20: motoriduttore standard con sezione di 12 x 10 mm."]
y0=y+40
out.append(f'<text x="730" y="{y0}" font-size="14" font-weight="bold" {F}>Glossario</text>')
for i,g in enumerate(gl): out.append(f'<text x="730" y="{y0+20+15*i}" font-size="10.5" {F}>{g}</text>')
out.append(f'<text x="{W-30}" y="{H-25}" font-size="12" text-anchor="end" {F}>Antweight drum — dati, pesi e prestazioni · Tav. 6/6</text>')
out.append('</svg>')
open('../sketches/tav6.svg','w').write("".join(out))
print("ok")
