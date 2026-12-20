# Tav. 4/4 del bozzetto v7: pesi e prestazioni. Uso: python3 render_v7_data.py <cartella di uscita>
import sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else '../sketches/v7'
os.makedirs(OUT, exist_ok=True)
W, H = 1400, 990
BW = 'font-weight="bold"'
F = 'font-family="DejaVu Sans, Arial, sans-serif"'
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#fff"/>',
       f'<rect x="10" y="10" width="{W-20}" height="{H-20}" fill="none" stroke="#000" stroke-width="1.5"/>']
def table(x, y, title, cols, rows, widths, total=None, note=None, right=()):
    o = [f'<text x="{x}" y="{y}" font-size="14" font-weight="bold" {F}>{title}</text>']
    y += 10; rh = 19; tw = sum(widths)
    def anc(c): return "end" if (cols[c].endswith("(g)") or c in right) else "start"
    o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{rh}" fill="#eee" stroke="#000" stroke-width="0.6"/>')
    cx = x
    for c, (t, wd) in enumerate(zip(cols, widths)):
        a = anc(c); tx = cx+wd-6 if a == "end" else cx+6
        o.append(f'<text x="{tx}" y="{y+13.5}" font-size="11" {BW} text-anchor="{a}" {F}>{t}</text>'); cx += wd
    y += rh
    allr = rows+([total] if total else [])
    for i, r in enumerate(allr):
        bold = total is not None and i == len(allr)-1
        o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{rh}" fill="{"#f4f4f4" if bold else "#fff"}" stroke="#000" stroke-width="0.4"/>')
        cx = x
        for c, (val, wd) in enumerate(zip(r, widths)):
            a = anc(c); tx = cx+wd-6 if a == "end" else cx+6
            o.append(f'<text x="{tx}" y="{y+13.5}" font-size="11" {BW if bold else ""} text-anchor="{a}" {F}>{val}</text>'); cx += wd
        y += rh
    if note:
        for j, line in enumerate(note):
            o.append(f'<text x="{x}" y="{y+16+14*j}" font-size="10.5" font-style="italic" {F}>{line}</text>')
        y += 16+14*len(note)
    return "".join(o), y

t, y = table(30, 40, "A. Gruppo arma: masse", ["Pezzo", "Materiale", "Massa (g)", "Fonte"], [
    ["Gabbia (2 crociere + 4 tiranti)", "titanio grado 5, SLM", "10,3", "bozzetto 3D"],
    ["4 impattori 4,5 x 7, punta a r 28", "acciaio temprato", "6,1", "bozzetto 3D"],
    ["4 viti M2 radiali degli impattori", "acciaio 12.9", "0,8", "bozzetto 3D"],
    ["2 cuscinetti a sfere MR106ZZ 6x10x3", "acciaio", "1,8", "bozzetto 3D"],
    ["2 perni cavi Ø6, uguali", "titanio", "3,3", "bozzetto 3D"],
    ["Flangia del motore", "alluminio 7075", "1,0", "bozzetto 3D"],
    ["Trascinatore (disco + 2 perni)", "titanio", "2,1", "bozzetto 3D"],
    ["Viti M2 di perni e flangia", "acciaio", "0,6", "stima"],
    ["Motore brushless 1806 circa 3000KV", "", "18,0", "stima di classe"]],
    [240, 150, 80, 110], ["Totale gruppo arma", "", "44,0", "26 g ruotano"])
out.append(t)
t, y = table(30, y+28, "B. Robot completo: masse", ["Pezzo", "Massa (g)", "Fonte"], [
    ["Gruppo arma (tabella A)", "44,0", "bozzetto 3D + stima"],
    ["Telaio + coperchio, nylon PA12, pareti 1,6", "38,3", "bozzetto 3D"],
    ["2 ruote Ø60 x 10", "14", "stima, 7 g l'una"],
    ["2 motoriduttori N20 12 V", "19", "stima, 9,5 g l'uno"],
    ["Ricevitore con regolatori della trazione", "3,5", "stima"],
    ["Regolatore (ESC) dell'arma, 4S", "5", "stima"],
    ["Batteria LiPo 4S circa 180 mAh", "22", "stima"],
    ["4 cuscinetti d'appoggio MR63ZZ + perni", "2", "stima"],
    ["Interruttore + LED", "2", "stima"],
    ["Fili, connettori, viti del telaio", "7", "stima"]],
    [320, 80, 200], ["Totale robot  (limite 149,5)", "≈ 157", "7,5 g di troppo"])
out.append(t)
t, y = table(30, y+28, "C. Come rientrare nel peso", ["Intervento", "Risparmio (g)", "Effetto"], [
    ["Pareti del telaio da 1,6 a 1,2 mm", "−3,0", "bozzetto 3D: 34,9 → 31,9 g"],
    ["Batteria LiPo 4S 150 mAh", "−3", "meno autonomia, 3 min bastano"],
    ["Ruote in spugna Ø60 da 5 g", "−4", "meno grip del TPU, da provare"]],
    [320, 80, 200], ["Totale", "−10", "≈ 147 g, 2,5 g di margine"],
    ["Riserva: gabbia in alluminio invece del titanio, −3,8 g ma energia da 69 a 61 J."], right=(1,))
out.append(t)

t, y = table(730, 40, "D. Prestazioni del drum (LiPo 4S, 16,8 V carica)", ["Dato", "v6 (3S, 2300KV)", "v7 (4S, 3000KV)"], [
    ["Giri a regime (stima 85%)", "24.600 al min", "42.800 al min"],
    ["Raggio alle punte", "18,5 mm", "28 mm"],
    ["Velocità delle punte", "172 km/h", "452 km/h"],
    ["Limite del regolamento", "965 km/h", "965 km/h"],
    ["Inerzia della parte rotante", "9,2 x 10⁻⁶ kg·m²", "6,9 x 10⁻⁶ kg·m²"],
    ["Energia immagazzinata", "31 J", "69 J"],
    ["Energia che arriva su un robot da 150 g", "26 J", "65 J"],
    ["Tempo per arrivare a regime", "0,6 s (15 A)", "0,8 s (25 A)"],
    ["Forza centrifuga su un impattore", "", "750 N (≈ 76 kg)"],
    ["Peso del robot", "≈ 181 g", "≈ 157 g → 147 g"]],
    [250, 170, 220])
out.append(t)
t, y = table(730, y+28, "E. Spessore di scocca perforabile da un colpo pieno", ["Materiale e angolo", "v6", "v7"], [
    ["PLA, colpo perpendicolare", "7,9 mm", "12,5 mm"],
    ["PLA, inclinata 30°", "5,9 mm", "9,4 mm"],
    ["PLA, inclinata 45°", "3,9 mm", "6,2 mm"],
    ["Vetroresina, perpendicolare", "4,2 mm", "6,7 mm"],
    ["Vetroresina, inclinata 30°", "3,2 mm", "5,1 mm"],
    ["Vetroresina, inclinata 45°", "2,1 mm", "3,4 mm"]],
    [250, 170, 220], None,
    ["Modello a tranciatura: un impattore stacca un tassello largo 9 mm e spesso 3 mm (perimetro 24 mm).",
     "Valori teorici di picco: rimbalzi e colpi di striscio ne scaricano solo una parte."])
out.append(t)
notes = ["Bilanciamento verificato sul bozzetto 3D: baricentro della parte rotante sull'asse (scarto sotto 0,001 mm),",
         "prodotti d'inerzia nulli. Ogni coppia di impattori è opposta alla stessa quota, quindi si bilancia da sola.",
         "Gli impattori: faccia d'attacco piatta, smusso sul dorso. La vite M2 12.9 regge circa 2 kN: margine 2,7 sui 750 N.",
         "Cuscinetti MR106ZZ (foro 6, esterno 10, spessore 3 mm): il limite di giri del modello esatto va verificato.",
         "Il motore 1806 a 3000KV su 4S è una stima di classe: va scelto il modello e verificata la corrente.",
         "Appoggi: 2 ruote + 2 pattini (MR63ZZ) sotto l'asse del drum, 47 mm più avanti; da capovolto gli stessi 4 punti sopra.",
         "Baricentro 12 mm davanti all'asse ruote e alla sua altezza: i pattini portano circa un quarto del peso.",
         "Si impenna solo oltre circa 0,4 g di accelerazione; in quel caso appoggia sullo spigolo posteriore del corpo.",
         "Avvio del drum: la reazione spinge il muso a terra. Frenata del drum: tende ad alzarlo."]
y0 = y+30
out.append(f'<text x="730" y="{y0}" font-size="14" font-weight="bold" {F}>Note</text>')
for i, g in enumerate(notes):
    out.append(f'<text x="730" y="{y0+20+15*i}" font-size="10.5" {F}>{g}</text>')
out.append(f'<text x="{W-30}" y="{H-25}" font-size="12" text-anchor="end" {F}>Antweight drum v7 — pesi e prestazioni · Tav. 4/4</text>')
out.append('</svg>')
open(f'{OUT}/tav4.svg', 'w').write("".join(out))
print("tav4")
