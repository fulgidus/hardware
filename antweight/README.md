# Antweight drum (150 g, CRIC 2027)

Bozzetti v5 del robot full combat con drum (ingombro 78,5 x 80 x 40 mm): telaio corto e largo, drum incassato e retto da due bracci a T (statore, perno, fili e cuscinetti d'appoggio sopra e sotto), motore 1806 dentro il drum in presa diretta, 3 placche simmetriche (2 laterali + 1 doppia centrale), ruote dentro i fianchi, batteria verticale dietro i motori, elettronica verticale davanti. Il drum è in `cad/model_v2.py`, il telaio in `cad/model.py`.

- `sketches/tav1.svg`: assieme, vista frontale, laterale, pianta e isometria (proiezione europea)
- `sketches/tav2.svg`: disposizione interna, isometria con coperchio sollevato
- `sketches/tav3.svg`: gruppo drum, tre viste ed esploso isometrico
- `sketches/tav4.svg`: drum in sezione longitudinale (supporti simmetrici: adattatore + cuscinetto 6703ZZ per lato, motore, trascinatore, fili)
- `sketches/tav5.svg`: esplosi del drum da due angolazioni, con il percorso dei fili
- `sketches/tav6.svg`: tabelle di masse, motore, prestazioni teoriche e glossario
- `sketches/tav7.svg`: velocità raggiungibili e spessore perforabile (PLA, vetroresina) a 0°, 30°, 45°
- `cad/model.py`, `cad/render.py`: modello CadQuery e generazione delle tavole (`pip install cadquery`, poi `python cad/render.py` da `cad/`)

Documento di progetto (regolamento, budget, design): https://claude.ai/artifact/G3tU1JLMfzQNGUFxjcUzUE

## Bozzetto v7 (`sketches/v7/`)
Ruote Ø60, drum a gabbia in titanio con 4 impattori a coppie opposte, LiPo 4S e motore 1806 circa 3000KV.
- tav1: assieme, ingombro 107 x 88 x 60 mm, suolo, appoggi e baricentro nei due orientamenti
- tav2: disposizione interna
- tav3: drum a gabbia, viste ed esploso
- tav4: pesi e prestazioni (circa 157 g, piano per 147 g; 452 km/h, 69 J)

Sorgenti: `cad/model_v7.py`, `cad/render_v7.py`, `cad/render_v7_data.py`.

## Bozzetto v7b (`sketches/v7b/`)
Telaio a nervature (longheroni a doppia T che diventano i bracci), scocca a 5 pannelli sostituibili, ruote nylon + TPU, motore Quanum BE1806 2700KV.
- tav1: assieme 109 x 88 x 60, suolo, appoggi, baricentro
- tav2: interno
- tav3: drum a gabbia
- tav4: esploso telaio + scocca
- tav5: masse da volume x densità (pezzi disegnati) e da scheda (pezzi comprati): 149,1 g; prestazioni

Sorgenti: `cad/model_v7b.py`, `cad/render_v7b.py`, `cad/render_v7b_data.py`.

## Bozzetto v8 (`sketches/v8/`, modello parametrico in `cad/v8/`)

- Drum a 2 crociere piane di titanio da lastra (3 mm), ruotate di 90°, unite da 4 distanziali Al filettati (uno per razza) con viti M2x6 da fuori
- 4 denti Hardox simmetrici (due facce d'attacco: il drum lavora anche in retromarcia, regolatore AM32 bidirezionale), in coda di rondine con vite M2 assiale
- Pattini: cuscinetti MR83ZZ (Ø8) che sporgono 1,5 mm sotto e 1 mm davanti alla traversa
- Paraurti posteriore a tetto (sul dorso il robot non resta in equilibrio), grate esagonali al posto delle finestre
- 148,9 g (68,9 disegnati + 80,1 comprati), margine 0,6 g; 407 km/h alle punte, 61 J (58 utili), spin-up circa 1 s
- Misure modificabili con `uv run cad/v8/customizer.py` dalla cartella antweight; ambiente gestito da uv, vedi `cad/v8/README.md`
