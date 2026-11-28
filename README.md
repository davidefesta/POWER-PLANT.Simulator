# POWER-PLANT.Simulator

**Simulatore di cicli termodinamici degli impianti energetici**

Simulatore interattivo dei principali cicli termodinamici degli impianti energetici:
impianti a vapore (Rankine/Hirn), turbine a gas (Joule-Brayton) e motori alternativi
(Otto, Diesel). Si cambiano i parametri con gli slider e il ciclo viene ricalcolato
in tempo reale, con diagrammi, bilanci energetici e una vista 3D animata dell'impianto.

**Vuoi provarlo?** Segui la guida passo passo in [Come avviarlo](#come-avviarlo).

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

## Come avviarlo

Il simulatore gira sul tuo computer: non c'è (ancora) una versione online.
Ci vogliono circa 5 minuti la prima volta.

> Nei comandi qui sotto, su **Windows** scrivi `python` al posto di `python3`.

### 1. Installa Python

Serve Python 3.9 o successivo. Per controllare se ce l'hai, apri un terminale
(vedi il passo 3) e scrivi `python3 --version`. Se non è installato, scaricalo da
[python.org/downloads](https://www.python.org/downloads/).
Su Windows, durante l'installazione spunta **"Add Python to PATH"**.

### 2. Scarica il progetto

In alto in questa pagina premi il pulsante verde **Code → Download ZIP** e
scompatta il file (ottieni la cartella `POWER-PLANT.Simulator-main`).

Se usi git, in alternativa:

```bash
git clone https://github.com/davidefesta/POWER-PLANT.Simulator.git
```

### 3. Apri un terminale nella cartella del progetto

- **macOS**: apri l'app *Terminale*, scrivi `cd ` (con lo spazio), trascina la
  cartella del progetto dentro la finestra e premi Invio.
- **Windows**: apri la cartella in Esplora file, clicca sulla barra dell'indirizzo,
  scrivi `cmd` e premi Invio.

### 4. Installa le librerie (solo la prima volta)

```bash
python3 -m pip install -r requirements.txt
```

### 5. Avvia il calcolo (backend)

```bash
python3 run_server.py
```

Lascia aperta questa finestra: deve restare accesa mentre usi il simulatore.

### 6. Avvia le pagine (frontend)

Apri **un secondo terminale** nella stessa cartella (come al passo 3) e scrivi:

```bash
python3 run_frontend.py
```

### 7. Apri il simulatore nel browser

- http://localhost:3000/simulatore.html — versione del corso
- http://localhost:3000/simulatore_completo.html — versione completa

Per chiudere tutto, premi **Ctrl+C** in entrambi i terminali.

### Se qualcosa non va

- **La pagina si apre ma non compaiono i risultati**: il backend del passo 5 non è
  acceso, oppure si è chiuso con un errore (guarda il primo terminale).
- **`command not found: python3`** (o `'python' non è riconosciuto` su Windows):
  Python non è installato o, su Windows, manca la spunta "Add Python to PATH".
- **`Address already in use`**: il simulatore è già acceso in un altro terminale;
  chiudi quello o usa direttamente il browser.
- La prima apertura richiede internet, perché la pagina scarica alcune librerie
  (React, Chart.js, Three.js).

Per sviluppatori: la documentazione interattiva delle API è su
http://localhost:8000/docs.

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

### Vista 3D dell'impianto

Il fluido scorre nell'impianto cambiando colore con il suo stato; le frecce mostrano gli scambi
con l'esterno (calore dal combustibile, calore ceduto, lavoro prodotto).

![Vista 3D dell'impianto a vapore con stati del ciclo e scambi di energia](Images/vista-3d.png)

### Versione del corso

![Pagina principale della versione del corso, con la scheda didattica del ciclo Rankine/Hirn](Images/simulatore-corso.png)

### Diagramma T-s

![Diagramma T-s del ciclo Hirn con la curva di saturazione](Images/diagramma-ts.png)

### Cicli della versione completa

![Pulsanti dei cicli disponibili nella versione completa](Images/cicli-versione-completa.png)

## Riferimenti

Il progetto prende come riferimento il corso di **Sistemi Energetici** dell'Università
degli Studi di Salerno (UniSa). Il repository non contiene materiale del corso
(dispense, slide o esercizi).

## Licenza

Distribuito con licenza MIT. Vedi [LICENSE](LICENSE).
