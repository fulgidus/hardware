# Antweight drum v8: modello parametrico

Tutto il robot è descritto in Python (CadQuery). Le misure stanno in `params.json`;
cambiandole si rigenerano pesi, prestazioni e le 5 tavole.

## Installazione (una volta)

Serve solo [uv](https://docs.astral.sh/uv/). Crea un ambiente isolato in `antweight/.venv` con le versioni fissate in `antweight/uv.lock`; il Python di sistema non viene toccato.

    cd antweight
    uv sync

## Uso con l'interfaccia (tipo Customizer)

    uv run cad/v8/customizer.py    # dalla cartella antweight; apre http://localhost:8765

- a sinistra ogni misura ha cursore + casella, raggruppate (Ruote, Telaio, Scocca, Drum, Motore, Pezzi comprati, Regolamento)
- **Salva** scrive `params.json`
- **Salva e rigenera** ricostruisce il modello (circa 15 s): in alto peso, margine, km/h, joule, giri contro il limite dei cuscinetti, ingombro; sotto le tavole
- **Salva come…** salva un preset in `presets/<nome>.json`, ricaricabile dal menu

## Uso da riga di comando

    uv run cad/v8/report.py        # stampa pesi e prestazioni
    uv run cad/v8/sheets.py cad/v8/out   # scrive cad/v8/tav1..5.svg + report.json

## File

- `schema.py`: elenco dei parametri con default, limiti e unità
- `model.py`: geometria di ogni pezzo e materiali
- `report.py`: masse = volume del modello × densità del materiale (fonti nella tav. 5); pezzi comprati da scheda tecnica
- `sheets.py`: tavole SVG in proiezione europea
