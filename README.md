# POWER-PLANT.Simulator

**Simulatore di cicli termodinamici degli impianti energetici**

Simulatore interattivo dei principali cicli termodinamici degli impianti energetici:
impianti a vapore (Rankine/Hirn), turbine a gas (Joule-Brayton) e motori alternativi
(Otto, Diesel). Si cambiano i parametri con gli slider e il ciclo viene ricalcolato
in tempo reale, con diagrammi, bilanci energetici e una vista 3D animata dell'impianto.

Il backend è scritto in Python (FastAPI) e usa [CoolProp](http://www.coolprop.org/)
per le proprietà reali del vapore d'acqua; il frontend è una pagina
HTML singola con React, Chart.js e Three.js caricati da CDN.

## Funzionalità

- **Simulazione live**: ogni modifica a un parametro ricalcola il ciclo (rendimento,
  lavoro netto, calori scambiati, lavoro di turbina/compressore/pompa).
- **Spiegazioni ed esperimenti per ogni ciclo**: una scheda didattica con panoramica,
  fasi del ciclo e componenti, più esperimenti guidati ("alza la temperatura del
  vapore a 550 °C…") che impostano i parametri e spiegano perché il rendimento cambia.
- **Diagrammi T-s** (e P-v per i motori alternativi) con i punti del ciclo numerati.
- **Limite di Carnot**: confronto del rendimento con quello del ciclo di Carnot
  che lavora fra le stesse temperature estreme (versione del corso).
- **Sweep parametrico**: grafico del rendimento al variare di un parametro scelto.
- **Confronto tra cicli**: tabella affiancata di due cicli con le differenze.
- **Analisi energetica**: grafico a cascata (waterfall) del bilancio dell'energia.
- **Vista 3D animata dell'impianto** (Three.js): caldaia, turbina, condensatore e
  pompa con il fluido che scorre; turbina a gas con compressore e turbina rotanti;
  motore a pistone con manovellismo e le quattro fasi.
- **Export** dei risultati in CSV e JSON.

## Le due versioni

| File | Versione | Cicli |
|---|---|---|
| `simulatore.html` | Corso di Sistemi Energetici | 6 |
| `simulatore_completo.html` | Completa | 8 |

Dalle due pagine si passa all'altra con il link in alto.

### Versione del corso (`simulatore.html`)

**Impianti a vapore**
- Rankine / Hirn (vapore saturo o surriscaldato)
- Rankine con risurriscaldamento
- Rankine con rigenerazione (spillamento)

**Impianti a gas**
- Joule-Brayton
- Joule-Brayton con rigenerazione
- Joule-Brayton con interrefrigerazione, espansioni ripetute e rigenerazione

### Versione completa (`simulatore_completo.html`)

**Rankine**
- Base
- Con risurriscaldamento (reheat)
- Con rigeneratore

**Brayton**
- Base
- Con rigeneratore
- Combinato (interrefrigerazione + risurriscaldamento + rigenerazione)

**Otto**
- Base

**Diesel**
- Base

## Installazione

Serve Python 3.9 o successivo.

```bash
git clone https://github.com/davidefesta/POWER-PLANT.Simulator.git
cd POWER-PLANT.Simulator
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Avvio

Servono due terminali, uno per il backend e uno per il frontend.

Backend (API su http://localhost:8000):

```bash
python3 run_server.py
```

Frontend (pagine su http://localhost:3000):

```bash
python3 run_frontend.py
```

Poi apri nel browser:

- http://localhost:3000/simulatore.html — versione del corso
- http://localhost:3000/simulatore_completo.html — versione completa

La documentazione interattiva delle API è su http://localhost:8000/docs.

## Struttura

```
server.py              API FastAPI (/simula/..., /diagramma/..., /sweep)
rankine_engine.py      Rankine base (CoolProp)
rankine_advanced.py    Reheat, rigenerativo
brayton_engine.py      Brayton base
brayton_advanced.py    Rigenerativo, combinato
otto_engine.py         Otto base
diesel_engine.py       Diesel
diagram_engine.py      Dati per i diagrammi T-s e P-v
run_server.py          Avvio backend (porta 8000)
run_frontend.py        Avvio frontend (porta 3000)
simulatore.html        Frontend, versione del corso
simulatore_completo.html  Frontend, versione completa
```

## Limiti noti

- **I diagrammi delle varianti mostrano il ciclo base**: per risurriscaldamento,
  rigenerazione, interrefrigerazione ecc. il diagramma T-s disegna il ciclo base
  della famiglia, non la variante; i valori numerici invece sono quelli della variante.
- **Il backend funziona solo in locale**: le pagine chiamano l'API su
  `http://localhost:8000`, quindi il simulatore va eseguito sul proprio computer
  con entrambi i server avviati. Non è pronto per essere pubblicato online così com'è.
- Il frontend carica React, Babel, Chart.js e Three.js da CDN: al primo avvio serve
  una connessione a internet.

## Screenshot

Gli screenshot vanno nella cartella [`docs/`](docs/).

<!-- Esempio, da decommentare quando aggiungi le immagini:
![Versione del corso](docs/simulatore-corso.png)
![Versione completa](docs/simulatore-completo.png)
![Vista 3D](docs/vista-3d.png)
-->

## Riferimenti

Il progetto prende come riferimento il corso di **Sistemi Energetici** dell'Università
degli Studi di Salerno (UniSa). Il repository non contiene materiale del corso
(dispense, slide o esercizi).

## Licenza

Distribuito con licenza MIT. Vedi [LICENSE](LICENSE).
