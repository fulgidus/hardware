# Parametri del robot: gruppo, chiave, etichetta, valore di default, min, max, passo, unità.
# Il file params.json contiene solo i valori; se manca una chiave vale il default qui sotto.
SCHEMA = [
 ("Ruote", [
  ("ruota_d", "Diametro ruota", 60.0, 40, 70, 1, "mm"),
  ("ruota_l", "Larghezza ruota", 10.0, 6, 14, 0.5, "mm"),
  ("pneu_t", "Spessore pneumatico TPU", 1.0, 0.8, 3, 0.1, "mm"),
  ("cerchio_t", "Spessore cerchio nylon", 0.8, 0.6, 2.5, 0.1, "mm"),
  ("disco_t", "Spessore disco a razze", 0.8, 0.6, 2.5, 0.1, "mm"),
 ]),
 ("Telaio", [
  ("corpo_h", "Altezza del corpo", 36.0, 28, 50, 1, "mm"),
  ("corpo_l", "Lunghezza del corpo", 46.0, 40, 60, 1, "mm"),
  ("ala_t", "Ali dei longheroni", 1.6, 1.0, 3, 0.1, "mm"),
  ("anima_t", "Anima dei longheroni", 1.0, 0.8, 3, 0.1, "mm"),
  ("braccio_t", "Spessore dei bracci", 5.0, 3, 8, 0.5, "mm"),
 ]),
 ("Scocca", [
  ("pannello_t", "Pannelli sopra/sotto", 0.8, 0.6, 2, 0.1, "mm"),
  ("prot_dav_t", "Protezione ruota, metà davanti", 1.4, 0.8, 3, 0.1, "mm"),
  ("prot_die_t", "Protezione ruota, metà dietro", 1.0, 0.6, 3, 0.1, "mm"),
  ("tetto_t", "Paraurti a tetto, spessore", 1.0, 0.6, 3, 0.1, "mm"),
  ("tetto_sp", "Paraurti a tetto, sporgenza dello spigolo", 8.0, 3, 15, 0.5, "mm"),
  ("hex_cella", "Grata esagonale, cella (tra lati piatti)", 5.0, 3, 10, 0.5, "mm"),
  ("hex_parete", "Grata esagonale, parete", 0.8, 0.5, 2, 0.1, "mm"),
 ]),
 ("Drum", [
  ("r_punte", "Raggio alle punte dei denti", 28.0, 20, 29, 0.5, "mm"),
  ("crociera_t", "Spessore crociere (lastra)", 3.0, 2, 5, 0.5, "mm"),
  ("crociera_y", "Distanza delle crociere dal centro", 17.0, 12, 22, 0.5, "mm"),
  ("crociera_mat", "Materiale crociere (Ti, Al)", "Ti", None, None, None, ""),
  ("distanz_d", "Diametro dei 4 distanziali", 3.4, 3.0, 5.0, 0.1, "mm"),
  ("braccio_w", "Larghezza razze crociera alla base", 5.5, 4, 10, 0.5, "mm"),
  ("dente_w", "Dente: larghezza tangenziale", 7.0, 5, 10, 0.5, "mm"),
  ("dente_a", "Dente: larghezza assiale", 5.0, 3, 8, 0.5, "mm"),
  ("dente_h", "Dente: altezza radiale", 9.0, 6, 12, 0.5, "mm"),
 ]),
 ("Motore arma", [
  ("kv", "KV", 2700, 1500, 3500, 50, "giri/V"),
  ("celle", "Celle LiPo", 4, 2, 4, 1, "S"),
  ("eta", "Giri a carico / a vuoto", 0.85, 0.6, 0.95, 0.01, ""),
  ("i_max", "Corrente massima motore", 18.0, 5, 40, 1, "A"),
  ("motore_g", "Massa motore", 21.0, 10, 40, 0.5, "g"),
  ("rpm_cusc", "Limite giri cuscinetti MR106ZZ", 45000, 10000, 80000, 1000, "giri/min"),
 ]),
 ("Componenti comprati (g)", [
  ("n20_g", "2 motoriduttori N20", 19.0, 10, 30, 0.5, "g"),
  ("lipo_g", "Batteria LiPo", 21.0, 8, 40, 0.5, "g"),
  ("esc_g", "Regolatore arma", 5.0, 2, 12, 0.5, "g"),
  ("rx_g", "Ricevitore + regolatori trazione", 3.5, 1, 10, 0.5, "g"),
  ("sw_g", "Interruttore + LED", 2.0, 0.5, 5, 0.5, "g"),
  ("fili_g", "Fili, connettori, viteria del drum", 4.5, 1, 10, 0.5, "g"),
  ("cusc_g", "2 cuscinetti MR106ZZ", 1.4, 0.5, 4, 0.1, "g"),
  ("pattini_g", "4 cuscinetti MR83ZZ dei pattini (0,67 g l'uno, LILY)", 2.68, 0.5, 6, 0.01, "g"),
 ]),
 ("Regolamento", [
  ("limite_g", "Limite di peso (con tolleranza)", 149.5, 100, 225, 0.5, "g"),
 ]),
]
DEFAULTS = {k: v for _, items in SCHEMA for (k, _l, v, *_r) in items}

import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
PFILE = os.path.join(HERE, "params.json")
class P(dict):
    __getattr__ = dict.__getitem__
def load(path=PFILE):
    p = dict(DEFAULTS)
    if os.path.exists(path):
        p.update(json.load(open(path)))
    return P(p)
def save(values, path=PFILE):
    clean = {}
    for k, v in values.items():
        if k not in DEFAULTS: continue
        d = DEFAULTS[k]
        clean[k] = v if isinstance(d, str) else (int(float(v)) if isinstance(d, int) else float(v))
    json.dump(clean, open(path, "w"), indent=1, ensure_ascii=False)
