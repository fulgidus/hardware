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
