# Antweight drum v8: modello parametrico

Tutto il robot è descritto in Python (CadQuery). Le misure stanno in `params.json`;
cambiandole si rigenerano pesi, prestazioni e le 5 tavole.

## Installazione (una volta)

    pip install cadquery

## Uso con l'interfaccia (tipo Customizer)

    python3 customizer.py          # apre http://localhost:8765

- a sinistra ogni misura ha cursore + casella, raggruppate (Ruote, Telaio, Scocca, Drum, Motore, Pezzi comprati, Regolamento)
- **Salva** scrive `params.json`
- **Salva e rigenera** ricostruisce il modello (circa 15 s): in alto peso, margine, km/h, joule, giri contro il limite dei cuscinetti, ingombro; sotto le tavole
- **Salva come…** salva un preset in `presets/<nome>.json`, ricaricabile dal menu

## Uso da riga di comando

    python3 report.py              # stampa pesi e prestazioni
    python3 sheets.py out          # scrive out/tav1..5.svg + out/report.json

## File

- `schema.py`: elenco dei parametri con default, limiti e unità
- `model.py`: geometria di ogni pezzo e materiali
- `report.py`: masse = volume del modello × densità del materiale (fonti nella tav. 5); pezzi comprati da scheda tecnica
- `sheets.py`: tavole SVG in proiezione europea
