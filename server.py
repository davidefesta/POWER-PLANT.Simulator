from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import inspect

from rankine_engine   import simula_rankine
from brayton_engine   import simula_brayton
from otto_engine      import simula_otto
from rankine_advanced import simula_rankine_reheat, simula_rankine_rigenerativo
from brayton_advanced import simula_brayton_rigenerativo, simula_brayton_combinato
from diesel_engine    import simula_diesel
from diagram_engine   import diagramma_rankine, diagramma_brayton, diagramma_otto, diagramma_diesel

app = FastAPI(title="Simulatore Impianti Industriali", version="0.1")

app.add_middleware(CORSMiddleware, allow_origins=["*"],
                   allow_methods=["*"], allow_headers=["*"])


# ─────────────────────────────────────────
#  MODELLI INPUT
# ─────────────────────────────────────────

class ParametriRankine(BaseModel):
    P_caldaia_bar:       float = 50
    T_vapore_C:          float = 400
    P_condensatore_bar:  float = 0.1
    eta_turbina:         float = 0.85
    eta_pompa:           float = 0.80

class ParametriBrayton(BaseModel):
    T_ingresso_C:          float = 25
    T_max_C:               float = 1200
    rapporto_compressione: float = 10
    eta_compressore:       float = 0.85
    eta_turbina:           float = 0.88

class ParametriOtto(BaseModel):
    T_ingresso_C:          float = 25
    P_ingresso_bar:        float = 1.0
    rapporto_compressione: float = 10
    T_max_C:               float = 2000
    eta_meccanico:         float = 0.90


# ─────────────────────────────────────────
#  ENDPOINT
# ─────────────────────────────────────────

@app.get("/")
def root():
    return {"messaggio": "Simulatore Impianti Industriali — API attiva"}

@app.post("/simula/rankine")
def endpoint_rankine(p: ParametriRankine):
    return simula_rankine(
        P_caldaia_bar      = p.P_caldaia_bar,
        T_vapore_C         = p.T_vapore_C,
        P_condensatore_bar = p.P_condensatore_bar,
        eta_turbina        = p.eta_turbina,
        eta_pompa          = p.eta_pompa
    )

@app.post("/simula/brayton")
def endpoint_brayton(p: ParametriBrayton):
    return simula_brayton(
        T_ingresso_C          = p.T_ingresso_C,
        T_max_C               = p.T_max_C,
        rapporto_compressione = p.rapporto_compressione,
        eta_compressore       = p.eta_compressore,
        eta_turbina           = p.eta_turbina
    )

@app.post("/simula/otto")
def endpoint_otto(p: ParametriOtto):
    return simula_otto(
        T_ingresso_C          = p.T_ingresso_C,
        P_ingresso_bar        = p.P_ingresso_bar,
        rapporto_compressione = p.rapporto_compressione,
        T_max_C               = p.T_max_C,
        eta_meccanico         = p.eta_meccanico
    )


# ─────────────────────────────────────────
#  MODELLI INPUT — AVANZATI
# ─────────────────────────────────────────

class ParametriRankineReheat(BaseModel):
    P_caldaia_bar:       float = 120
    T_vapore_C:          float = 540
    P_reheat_bar:        float = 20
    T_reheat_C:          float = 540
    P_condensatore_bar:  float = 0.05
    eta_turbina:         float = 0.87
    eta_pompa:           float = 0.82

class ParametriRankineRigenerativo(BaseModel):
    P_caldaia_bar:       float = 80
    T_vapore_C:          float = 450
    P_estrazione_bar:    float = 5
    P_condensatore_bar:  float = 0.08
    eta_turbina:         float = 0.85
    eta_pompa:           float = 0.80

class ParametriBraytonRigenerativo(BaseModel):
    T_ingresso_C:              float = 25
    T_max_C:                   float = 1200
    rapporto_compressione:     float = 10
    eta_compressore:           float = 0.85
    eta_turbina:               float = 0.88
    efficienza_rigeneratore:   float = 0.80


# ─────────────────────────────────────────
#  ENDPOINT AVANZATI
# ─────────────────────────────────────────

@app.post("/simula/rankine/reheat")
def endpoint_rankine_reheat(p: ParametriRankineReheat):
    return simula_rankine_reheat(
        P_caldaia_bar      = p.P_caldaia_bar,
        T_vapore_C         = p.T_vapore_C,
        P_reheat_bar       = p.P_reheat_bar,
        T_reheat_C         = p.T_reheat_C,
        P_condensatore_bar = p.P_condensatore_bar,
        eta_turbina        = p.eta_turbina,
        eta_pompa          = p.eta_pompa
    )

@app.post("/simula/rankine/rigenerativo")
def endpoint_rankine_rigenerativo(p: ParametriRankineRigenerativo):
    return simula_rankine_rigenerativo(
        P_caldaia_bar      = p.P_caldaia_bar,
        T_vapore_C         = p.T_vapore_C,
        P_estrazione_bar   = p.P_estrazione_bar,
        P_condensatore_bar = p.P_condensatore_bar,
        eta_turbina        = p.eta_turbina,
        eta_pompa          = p.eta_pompa
    )

@app.post("/simula/brayton/rigenerativo")
def endpoint_brayton_rigenerativo(p: ParametriBraytonRigenerativo):
    return simula_brayton_rigenerativo(
        T_ingresso_C             = p.T_ingresso_C,
        T_max_C                  = p.T_max_C,
        rapporto_compressione    = p.rapporto_compressione,
        eta_compressore          = p.eta_compressore,
        eta_turbina              = p.eta_turbina,
        efficienza_rigeneratore  = p.efficienza_rigeneratore
    )


# ─────────────────────────────────────────
#  MODELLI INPUT — AVANZATI v2
# ─────────────────────────────────────────

class ParametriBraytonCombinato(BaseModel):
    T_ingresso_C:             float = 25
    T_max_C:                  float = 1300
    rapporto_compressione:    float = 16
    eta_compressore:          float = 0.87
    eta_turbina:              float = 0.89
    efficienza_rigeneratore:  float = 0.85


# ─────────────────────────────────────────
#  ENDPOINT AVANZATI v2
# ─────────────────────────────────────────

@app.post("/simula/brayton/combinato")
def endpoint_brayton_combinato(p: ParametriBraytonCombinato):
    return simula_brayton_combinato(
        T_ingresso_C            = p.T_ingresso_C,
        T_max_C                 = p.T_max_C,
        rapporto_compressione   = p.rapporto_compressione,
        eta_compressore         = p.eta_compressore,
        eta_turbina             = p.eta_turbina,
        efficienza_rigeneratore = p.efficienza_rigeneratore
    )


# ─────────────────────────────────────────
#  DIESEL
# ─────────────────────────────────────────

class ParametriDiesel(BaseModel):
    T_ingresso_C:          float = 25
    P_ingresso_bar:        float = 1.0
    rapporto_compressione: float = 18
    T_max_C:               float = 1500
    eta_meccanico:         float = 0.90

@app.post("/simula/diesel")
def endpoint_diesel(p: ParametriDiesel):
    try:
        return simula_diesel(
            T_ingresso_C          = p.T_ingresso_C,
            P_ingresso_bar        = p.P_ingresso_bar,
            rapporto_compressione = p.rapporto_compressione,
            T_max_C               = p.T_max_C,
            eta_meccanico         = p.eta_meccanico,
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))


# ─────────────────────────────────────────
#  SWEEP PARAMETRICO
# ─────────────────────────────────────────

_FUNZIONI = {
    "rankine":      simula_rankine,
    "rankine_reheat": simula_rankine_reheat,
    "rankine_rig":  simula_rankine_rigenerativo,
    "brayton":      simula_brayton,
    "brayton_rig":  simula_brayton_rigenerativo,
    "brayton_comb": simula_brayton_combinato,
    "otto":         simula_otto,
    "diesel":       simula_diesel,
}

_ETA_KEYS = {
    "rankine":      "rendimento_%",
    "rankine_reheat":"rendimento_%",
    "rankine_rig":  "rendimento_%",
    "brayton":      "rendimento_%",
    "brayton_rig":  "rendimento_%",
    "brayton_comb": "rendimento_%",
    "otto":         "rendimento_reale_%",
    "diesel":       "rendimento_reale_%",
}

class SweepRequest(BaseModel):
    ciclo:        str
    param:        str
    min_val:      float
    max_val:      float
    steps:        int            = 25
    params_fissi: Dict[str, Any] = {}

@app.post("/sweep")
def sweep(req: SweepRequest):
    fn = _FUNZIONI.get(req.ciclo)
    if fn is None:
        raise HTTPException(status_code=404, detail=f"Ciclo '{req.ciclo}' non trovato")

    eta_key  = _ETA_KEYS.get(req.ciclo, "rendimento_%")
    fn_params = set(inspect.signature(fn).parameters.keys())

    values = [
        req.min_val + (req.max_val - req.min_val) * i / max(req.steps - 1, 1)
        for i in range(req.steps)
    ]

    risultati = []
    for v in values:
        params = {k: vv for k, vv in req.params_fissi.items() if k in fn_params}
        params[req.param] = v
        try:
            r = fn(**params)
            risultati.append({"x": round(v, 5), "y": r.get(eta_key, 0)})
        except Exception:
            risultati.append({"x": round(v, 5), "y": None})

    return {
        "sweep":   risultati,
        "param":   req.param,
        "eta_key": eta_key,
        "ciclo":   req.ciclo,
    }


# ─────────────────────────────────────────
#  ENDPOINT DIAGRAMMI T-s / P-v
# ─────────────────────────────────────────

class ParamDiagRankine(BaseModel):
    P_caldaia_bar:       float = 50
    T_vapore_C:          float = 400
    P_condensatore_bar:  float = 0.1
    eta_turbina:         float = 0.85
    eta_pompa:           float = 0.80

class ParamDiagBrayton(BaseModel):
    T_ingresso_C:          float = 25
    T_max_C:               float = 1200
    rapporto_compressione: float = 10
    eta_compressore:       float = 0.85
    eta_turbina:           float = 0.88

class ParamDiagOtto(BaseModel):
    T_ingresso_C:          float = 25
    P_ingresso_bar:        float = 1.0
    rapporto_compressione: float = 10
    T_max_C:               float = 2000
    eta_meccanico:         float = 0.90

@app.post("/diagramma/rankine")
def diag_rankine(p: ParamDiagRankine):
    return diagramma_rankine(
        P_caldaia_bar      = p.P_caldaia_bar,
        T_vapore_C         = p.T_vapore_C,
        P_condensatore_bar = p.P_condensatore_bar,
        eta_turbina        = p.eta_turbina,
        eta_pompa          = p.eta_pompa
    )

@app.post("/diagramma/brayton")
def diag_brayton(p: ParamDiagBrayton):
    return diagramma_brayton(
        T_ingresso_C          = p.T_ingresso_C,
        T_max_C               = p.T_max_C,
        rapporto_compressione = p.rapporto_compressione,
        eta_compressore       = p.eta_compressore,
        eta_turbina           = p.eta_turbina
    )

@app.post("/diagramma/otto")
def diag_otto(p: ParamDiagOtto):
    return diagramma_otto(
        T_ingresso_C          = p.T_ingresso_C,
        P_ingresso_bar        = p.P_ingresso_bar,
        rapporto_compressione = p.rapporto_compressione,
        T_max_C               = p.T_max_C,
        eta_meccanico         = p.eta_meccanico
    )

class ParamDiagDiesel(BaseModel):
    T_ingresso_C:          float = 25
    P_ingresso_bar:        float = 1.0
    rapporto_compressione: float = 18
    T_max_C:               float = 1500
    eta_meccanico:         float = 0.90

@app.post("/diagramma/diesel")
def diag_diesel(p: ParamDiagDiesel):
    try:
        return diagramma_diesel(
            T_ingresso_C          = p.T_ingresso_C,
            P_ingresso_bar        = p.P_ingresso_bar,
            rapporto_compressione = p.rapporto_compressione,
            T_max_C               = p.T_max_C,
            eta_meccanico         = p.eta_meccanico,
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))