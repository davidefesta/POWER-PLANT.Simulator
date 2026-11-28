"""
diagram_engine.py
Genera i dati per i diagrammi T-s (temperatura-entropia) di ogni ciclo.
Restituisce strutture JSON-serializzabili con punti di stato, linee di processo
e (per Rankine) la cupola di saturazione.
"""

import math
from CoolProp.CoolProp import PropsSI


# ─────────────────────────────────────────────────────────────
#  UTILITÀ
# ─────────────────────────────────────────────────────────────

def _pt(T_K, s_Jkg):
    """Restituisce un punto {x, y} con entropia in kJ/kg·K e T in °C."""
    return {"x": round(s_Jkg / 1000, 4), "y": round(T_K - 273.15, 2)}


def _linspace(a, b, n):
    if n < 2:
        return [a]
    return [a + (b - a) * i / (n - 1) for i in range(n)]


# ─────────────────────────────────────────────────────────────
#  CUPOLA DI SATURAZIONE (acqua)
# ─────────────────────────────────────────────────────────────

def _cupola_acqua(n=120):
    """
    Restituisce due liste di punti {x,y} (liquido saturo e vapore saturo)
    da T_triple (0.01 °C) a T_critica (373.95 °C).
    """
    T_triple = 273.17
    T_crit   = 647.0
    temps    = _linspace(T_triple, T_crit, n)

    liq, vap = [], []
    for T in temps:
        try:
            liq.append(_pt(T, PropsSI('S', 'T', T, 'Q', 0, 'Water')))
            vap.append(_pt(T, PropsSI('S', 'T', T, 'Q', 1, 'Water')))
        except Exception:
            pass
    # Chiudi la cupola al punto critico
    T_c = 647.096
    s_c = PropsSI('S', 'T', T_c - 0.1, 'Q', 0.5, 'Water')
    chiusura = _pt(T_c, s_c)
    liq.append(chiusura)
    vap.append(chiusura)
    return liq, vap


# ─────────────────────────────────────────────────────────────
#  RANKINE — diagramma T-s
# ─────────────────────────────────────────────────────────────

def diagramma_rankine(P_caldaia_bar=50, T_vapore_C=400,
                      P_condensatore_bar=0.1,
                      eta_turbina=0.85, eta_pompa=0.80, n=30):
    P_cald = P_caldaia_bar * 1e5
    P_cond = P_condensatore_bar * 1e5
    T3     = T_vapore_C + 273.15

    # ── Punti di stato ────────────────────────────────────────
    h1 = PropsSI('H', 'P', P_cond, 'Q', 0, 'Water')
    s1 = PropsSI('S', 'P', P_cond, 'Q', 0, 'Water')
    T1 = PropsSI('T', 'P', P_cond, 'Q', 0, 'Water')
    v1 = 1 / PropsSI('D', 'P', P_cond, 'Q', 0, 'Water')

    lav_pompa = v1 * (P_cald - P_cond) / eta_pompa
    h2 = h1 + lav_pompa
    s2 = PropsSI('S', 'P', P_cald, 'H', h2, 'Water')
    T2 = PropsSI('T', 'P', P_cald, 'H', h2, 'Water')

    h3 = PropsSI('H', 'P', P_cald, 'T', T3, 'Water')
    s3 = PropsSI('S', 'P', P_cald, 'T', T3, 'Water')

    h4_is = PropsSI('H', 'P', P_cond, 'S', s3, 'Water')
    h4    = h3 - eta_turbina * (h3 - h4_is)
    s4    = PropsSI('S', 'P', P_cond, 'H', h4, 'Water')
    T4    = PropsSI('T', 'P', P_cond, 'H', h4, 'Water')

    punti = [
        {"id": "1", "label": "1 – liq. saturo (cond.)", **_pt(T1, s1)},
        {"id": "2", "label": "2 – uscita pompa",       **_pt(T2, s2)},
        {"id": "3", "label": "3 – vapore surriscaldato",**_pt(T3, s3)},
        {"id": "4", "label": "4 – uscita turbina",     **_pt(T4, s4)},
    ]

    # ── Processo 1→2: pompa (quasi isentropica) ───────────────
    proc_pompa = [_pt(T1, s1), _pt(T2, s2)]

    # ── Processo 2→3: riscaldamento a P_cald ─────────────────
    proc_caldaia = []
    P_crit = PropsSI('Pcrit', 'Water')
    if P_cald >= P_crit:
        # Ciclo ipercritico: nessun cambio di fase, riscaldamento continuo lungo l'isobara
        for h in _linspace(h2, h3, n):
            try:
                proc_caldaia.append(_pt(
                    PropsSI('T', 'P', P_cald, 'H', h, 'Water'),
                    PropsSI('S', 'P', P_cald, 'H', h, 'Water')
                ))
            except Exception:
                pass
        h_sl = h_sv = None
    else:
        h_sl = PropsSI('H', 'P', P_cald, 'Q', 0, 'Water')
        T_sl = PropsSI('T', 'P', P_cald, 'Q', 0, 'Water')

    # Subcooled → sat. liquid
    for h in (_linspace(h2, h_sl, n // 3) if h_sl is not None else []):
        try:
            proc_caldaia.append(_pt(
                PropsSI('T', 'P', P_cald, 'H', h, 'Water'),
                PropsSI('S', 'P', P_cald, 'H', h, 'Water')
            ))
        except Exception:
            pass

    # Sat. liquid → sat. vapor (cambio di fase, T costante)
    if h_sl is not None:
        h_sv = PropsSI('H', 'P', P_cald, 'Q', 1, 'Water')
    for q in (_linspace(0, 1, n // 2) if h_sl is not None else []):
        try:
            proc_caldaia.append(_pt(
                T_sl,
                PropsSI('S', 'P', P_cald, 'Q', q, 'Water')
            ))
        except Exception:
            pass

    # Sat. vapor → surriscaldato
    for h in (_linspace(h_sv, h3, n // 3) if h_sv is not None else []):
        try:
            proc_caldaia.append(_pt(
                PropsSI('T', 'P', P_cald, 'H', h, 'Water'),
                PropsSI('S', 'P', P_cald, 'H', h, 'Water')
            ))
        except Exception:
            pass

    # ── Processo 3→4: espansione turbina (isentropica reale) ──
    proc_turbina = []
    for h in _linspace(h3, h4, n):
        # s varia linearmente tra s3 e s4 (approssimazione lineare)
        frac = (h - h3) / (h4 - h3)
        s_i  = s3 + frac * (s4 - s3)
        T_i  = T3 + frac * (T4 - T3)
        proc_turbina.append(_pt(T_i, s_i))

    # ── Processo 4→1: condensazione ───────────────────────────
    T_sat_cond = PropsSI('T', 'P', P_cond, 'Q', 0, 'Water')
    x4 = PropsSI('Q', 'P', P_cond, 'H', h4, 'Water')

    proc_condensatore = []
    if x4 >= 0 and x4 <= 1:
        # Dentro la cupola — T costante, si desatura
        for q in _linspace(float(x4), 0, n):
            try:
                proc_condensatore.append(_pt(
                    T_sat_cond,
                    PropsSI('S', 'P', P_cond, 'Q', q, 'Water')
                ))
            except Exception:
                pass
    else:
        # Vapore surriscaldato allo scarico turbina — prima raffredda, poi condensa
        h_sv_cond = PropsSI('H', 'P', P_cond, 'Q', 1, 'Water')
        for h in _linspace(h4, h_sv_cond, n // 2):
            try:
                proc_condensatore.append(_pt(
                    PropsSI('T', 'P', P_cond, 'H', h, 'Water'),
                    PropsSI('S', 'P', P_cond, 'H', h, 'Water')
                ))
            except Exception:
                pass
        for q in _linspace(1, 0, n // 2):
            try:
                proc_condensatore.append(_pt(
                    T_sat_cond,
                    PropsSI('S', 'P', P_cond, 'Q', q, 'Water')
                ))
            except Exception:
                pass

    cupola_liq, cupola_vap = _cupola_acqua()

    return {
        "tipo": "T-s",
        "x_label": "Entropia s [kJ/kg·K]",
        "y_label": "Temperatura T [°C]",
        "punti": punti,
        "processi": [
            {"id": "pompa",        "label": "1→2 Pompa",        "colore": "#94a3b8", "punti": proc_pompa},
            {"id": "caldaia",      "label": "2→3 Caldaia",      "colore": "#ef4444", "punti": proc_caldaia},
            {"id": "turbina",      "label": "3→4 Turbina",      "colore": "#3b82f6", "punti": proc_turbina},
            {"id": "condensatore", "label": "4→1 Condensatore", "colore": "#06b6d4", "punti": proc_condensatore},
        ],
        "cupola": {"liq": cupola_liq, "vap": cupola_vap},
    }


# ─────────────────────────────────────────────────────────────
#  BRAYTON — diagramma T-s
# ─────────────────────────────────────────────────────────────

def diagramma_brayton(T_ingresso_C=25, T_max_C=1200,
                      rapporto_compressione=10,
                      eta_compressore=0.85, eta_turbina=0.88, n=40):
    gamma = 1.4
    cp    = 1005

    T1 = T_ingresso_C + 273.15
    T3 = T_max_C + 273.15
    rc = rapporto_compressione

    # Stato reale
    T2_is = T1 * (rc ** ((gamma - 1) / gamma))
    lav_c = cp * (T2_is - T1) / eta_compressore
    T2    = T1 + lav_c / cp

    T4_is = T3 / (rc ** ((gamma - 1) / gamma))
    lav_t = eta_turbina * cp * (T3 - T4_is)
    T4    = T3 - lav_t / cp

    # Entropia relativa (s1 = 0 come riferimento)
    # Isobara: Δs = cp * ln(T_b / T_a)
    # Isentropica ideale: Δs = 0 (ma con irreversibilità: Δs > 0)
    s1 = 0.0
    # 1→2 compressore reale: s aumenta
    s2 = s1 + cp * math.log(T2 / T1) - (cp - cp / gamma) * math.log(rc ** ((gamma - 1) / gamma))
    # semplificato: per compressore reale, s2 = s1 + cp*ln(T2/T1) - R*ln(P2/P1)
    # con R = cp*(1-1/gamma), P2/P1 = rc
    R  = cp * (1 - 1 / gamma)   # ~287 J/kg·K per aria
    s2 = s1 + cp * math.log(T2 / T1) - R * math.log(rc)

    # 2→3 isobara: s3 = s2 + cp*ln(T3/T2)
    s3 = s2 + cp * math.log(T3 / T2)

    # 3→4 turbina reale: s4 = s3 + cp*ln(T4/T3) - R*ln(P4/P3)
    # P4/P3 = 1/rc → ln(P4/P3) = -ln(rc)
    s4 = s3 + cp * math.log(T4 / T3) - R * math.log(1 / rc)

    punti = [
        {"id": "1", "label": f"1 – Ingresso ({T1-273.15:.0f}°C)", **_pt(T1, s1)},
        {"id": "2", "label": f"2 – Uscita compressore ({T2-273.15:.0f}°C)", **_pt(T2, s2)},
        {"id": "3", "label": f"3 – Ingresso turbina ({T3-273.15:.0f}°C)", **_pt(T3, s3)},
        {"id": "4", "label": f"4 – Uscita turbina ({T4-273.15:.0f}°C)", **_pt(T4, s4)},
    ]

    def isobara(T_a, s_a, T_b, n):
        """Punti lungo un'isobara da (T_a,s_a) a (T_b, s_b)."""
        pts = []
        for T in _linspace(T_a, T_b, n):
            s = s_a + cp * math.log(T / T_a)
            pts.append(_pt(T, s))
        return pts

    def isentropica_reale(T_a, s_a, T_b, s_b, n):
        """Interpolazione lineare tra due punti (compressore/turbina reali)."""
        return [
            _pt(T_a + (T_b - T_a) * i / (n - 1),
                s_a + (s_b - s_a) * i / (n - 1))
            for i in range(n)
        ]

    proc_compressore   = isentropica_reale(T1, s1, T2, s2, n)
    proc_combustione   = isobara(T2, s2, T3, n)
    proc_turbina       = isentropica_reale(T3, s3, T4, s4, n)
    proc_scarico       = isobara(T4, s4, T1, n)

    return {
        "tipo": "T-s",
        "x_label": "Entropia relativa s [kJ/kg·K]",
        "y_label": "Temperatura T [°C]",
        "punti": punti,
        "processi": [
            {"id": "compressore", "label": "1→2 Compressore", "colore": "#94a3b8", "punti": proc_compressore},
            {"id": "combustione", "label": "2→3 Combustione", "colore": "#ef4444", "punti": proc_combustione},
            {"id": "turbina",     "label": "3→4 Turbina",     "colore": "#3b82f6", "punti": proc_turbina},
            {"id": "scarico",     "label": "4→1 Scarico",     "colore": "#06b6d4", "punti": proc_scarico},
        ],
        "cupola": None,
    }


# ─────────────────────────────────────────────────────────────
#  OTTO — diagramma T-s + P-v
# ─────────────────────────────────────────────────────────────

def diagramma_otto(T_ingresso_C=25, P_ingresso_bar=1.0,
                   rapporto_compressione=10, T_max_C=2000,
                   eta_meccanico=0.90, n=40):
    gamma = 1.4
    cp    = 1005
    cv    = 718
    R     = cp - cv  # ~287

    T1 = T_ingresso_C + 273.15
    T3 = T_max_C + 273.15
    P1 = P_ingresso_bar * 1e5
    rc = rapporto_compressione

    T2 = T1 * (rc ** (gamma - 1))
    T4 = T3 / (rc ** (gamma - 1))
    P2 = P1 * (rc ** gamma)
    P3 = P2 * (T3 / T2)
    P4 = P1 * (T4 / T1)

    # Volumi specifici
    v1 = R * T1 / P1
    v2 = v1 / rc
    v3 = v2      # isocora: v3 = v2
    v4 = v1      # isocora: v4 = v1

    # Entropie relative (s1 = 0)
    s1 = 0.0
    s2 = s1  # isentropica: Δs = 0
    # Isocora 2→3: ds = cv * dT/T  →  Δs = cv * ln(T3/T2)
    s3 = s2 + cv * math.log(T3 / T2)
    s4 = s3  # isentropica: Δs = 0
    # Isocora 4→1: Δs = cv * ln(T1/T4)  (negativo, calore ceduto)

    punti_ts = [
        {"id": "1", "label": f"1 ({T1-273.15:.0f}°C)", **_pt(T1, s1)},
        {"id": "2", "label": f"2 ({T2-273.15:.0f}°C)", **_pt(T2, s2)},
        {"id": "3", "label": f"3 ({T3-273.15:.0f}°C)", **_pt(T3, s3)},
        {"id": "4", "label": f"4 ({T4-273.15:.0f}°C)", **_pt(T4, s4)},
    ]

    def isocora_ts(T_a, s_a, T_b, n):
        pts = []
        for T in _linspace(T_a, T_b, n):
            s = s_a + cv * math.log(T / T_a)
            pts.append(_pt(T, s))
        return pts

    proc_ts = [
        {"id": "comp",   "label": "1→2 Compressione", "colore": "#94a3b8",
         "punti": [_pt(T1, s1), _pt(T2, s2)]},
        {"id": "comb",   "label": "2→3 Combustione",  "colore": "#ef4444",
         "punti": isocora_ts(T2, s2, T3, n)},
        {"id": "exp",    "label": "3→4 Espansione",   "colore": "#3b82f6",
         "punti": [_pt(T3, s3), _pt(T4, s4)]},
        {"id": "scarico","label": "4→1 Scarico",      "colore": "#06b6d4",
         "punti": isocora_ts(T4, s4, T1, n)},
    ]

    # ── Diagramma P-v ─────────────────────────────────────────
    def _pv(P_Pa, v_m3kg):
        return {"x": round(v_m3kg * 1000, 4), "y": round(P_Pa / 1e5, 4)}  # [L/kg], [bar]

    def isentropica_pv(v_a, P_a, v_b, n):
        # P*v^gamma = cost
        C = P_a * v_a ** gamma
        pts = []
        for v in _linspace(v_a, v_b, n):
            pts.append(_pv(C / v ** gamma, v))
        return pts

    def isocora_pv(v, P_a, P_b, n):
        return [_pv(P_a + (P_b - P_a) * i / (n - 1), v) for i in range(n)]

    punti_pv = [
        {"id": "1", "label": f"1 ({P1/1e5:.1f} bar)", "x": round(v1*1000,4), "y": round(P1/1e5,4)},
        {"id": "2", "label": f"2 ({P2/1e5:.1f} bar)", "x": round(v2*1000,4), "y": round(P2/1e5,4)},
        {"id": "3", "label": f"3 ({P3/1e5:.1f} bar)", "x": round(v3*1000,4), "y": round(P3/1e5,4)},
        {"id": "4", "label": f"4 ({P4/1e5:.1f} bar)", "x": round(v4*1000,4), "y": round(P4/1e5,4)},
    ]

    proc_pv = [
        {"id": "comp",    "label": "1→2 Compressione", "colore": "#94a3b8",
         "punti": isentropica_pv(v1, P1, v2, n)},
        {"id": "comb",    "label": "2→3 Combustione",  "colore": "#ef4444",
         "punti": isocora_pv(v2, P2, P3, n)},
        {"id": "exp",     "label": "3→4 Espansione",   "colore": "#3b82f6",
         "punti": isentropica_pv(v3, P3, v4, n)},
        {"id": "scarico", "label": "4→1 Scarico",      "colore": "#06b6d4",
         "punti": isocora_pv(v1, P4, P1, n)},
    ]

    return {
        "ts": {
            "tipo": "T-s",
            "x_label": "Entropia relativa s [kJ/kg·K]",
            "y_label": "Temperatura T [°C]",
            "punti": punti_ts,
            "processi": proc_ts,
            "cupola": None,
        },
        "pv": {
            "tipo": "P-v",
            "x_label": "Volume specifico v [L/kg]",
            "y_label": "Pressione P [bar]",
            "punti": punti_pv,
            "processi": proc_pv,
            "cupola": None,
        }
    }


# ─────────────────────────────────────────────────────────────
#  DIESEL — diagramma T-s + P-v
# ─────────────────────────────────────────────────────────────

def diagramma_diesel(T_ingresso_C=25, P_ingresso_bar=1.0,
                     rapporto_compressione=18, T_max_C=1500,
                     eta_meccanico=0.90, n=40):
    gamma = 1.4
    cp    = 1005
    cv    = 718
    R     = cp - cv

    T1 = T_ingresso_C + 273.15
    P1 = P_ingresso_bar * 1e5
    T3 = T_max_C + 273.15
    rc = rapporto_compressione

    T2 = T1 * (rc ** (gamma - 1))
    P2 = P1 * (rc ** gamma)
    v1 = R * T1 / P1
    v2 = v1 / rc

    rco = T3 / T2
    P3  = P2
    v3  = v2 * rco
    re  = rc / rco
    T4  = T3 * ((1.0 / re) ** (gamma - 1))
    P4  = P1 * (T4 / T1)
    v4  = v1

    # ── T-s ──────────────────────────────────────────────────
    s1 = 0.0
    s2 = s1          # isentropica: Δs = 0
    s3 = s2 + cp * math.log(T3 / T2)   # isobarica: Δs = cp·ln(T3/T2)
    s4 = s3          # isentropica: Δs = 0

    punti_ts = [
        {"id": "1", "label": f"1 ({T1-273.15:.0f}°C)", **_pt(T1, s1)},
        {"id": "2", "label": f"2 ({T2-273.15:.0f}°C)", **_pt(T2, s2)},
        {"id": "3", "label": f"3 ({T3-273.15:.0f}°C)", **_pt(T3, s3)},
        {"id": "4", "label": f"4 ({T4-273.15:.0f}°C)", **_pt(T4, s4)},
    ]

    def isobara_ts(T_a, s_a, T_b, n):
        pts = []
        for T in _linspace(T_a, T_b, n):
            s = s_a + cp * math.log(T / T_a)
            pts.append(_pt(T, s))
        return pts

    def isocora_ts(T_a, s_a, T_b, n):
        pts = []
        for T in _linspace(T_a, T_b, n):
            s = s_a + cv * math.log(T / T_a)
            pts.append(_pt(T, s))
        return pts

    proc_ts = [
        {"id": "comp",  "label": "1→2 Compressione", "colore": "#94a3b8",
         "punti": [_pt(T1, s1), _pt(T2, s2)]},
        {"id": "comb",  "label": "2→3 Combustione",  "colore": "#ef4444",
         "punti": isobara_ts(T2, s2, T3, n)},
        {"id": "exp",   "label": "3→4 Espansione",   "colore": "#7c3aed",
         "punti": [_pt(T3, s3), _pt(T4, s4)]},
        {"id": "scar",  "label": "4→1 Scarico",      "colore": "#06b6d4",
         "punti": isocora_ts(T4, s4, T1, n)},
    ]

    # ── P-v ──────────────────────────────────────────────────
    def _pv(P_Pa, v_m3kg):
        return {"x": round(v_m3kg * 1000, 4), "y": round(P_Pa / 1e5, 4)}

    def isentropica_pv(v_a, P_a, v_b, n):
        C = P_a * v_a ** gamma
        return [_pv(C / v ** gamma, v) for v in _linspace(v_a, v_b, n)]

    def isocora_pv(v, P_a, P_b, n):
        return [_pv(P_a + (P_b - P_a) * i / (n - 1), v) for i in range(n)]

    def isobara_pv(P, v_a, v_b, n):
        return [_pv(P, v_a + (v_b - v_a) * i / (n - 1)) for i in range(n)]

    punti_pv = [
        {"id": "1", "label": f"1 ({P1/1e5:.1f} bar)", "x": round(v1*1000,4), "y": round(P1/1e5,4)},
        {"id": "2", "label": f"2 ({P2/1e5:.1f} bar)", "x": round(v2*1000,4), "y": round(P2/1e5,4)},
        {"id": "3", "label": f"3 ({P3/1e5:.1f} bar)", "x": round(v3*1000,4), "y": round(P3/1e5,4)},
        {"id": "4", "label": f"4 ({P4/1e5:.1f} bar)", "x": round(v4*1000,4), "y": round(P4/1e5,4)},
    ]

    proc_pv = [
        {"id": "comp",  "label": "1→2 Compressione", "colore": "#94a3b8",
         "punti": isentropica_pv(v1, P1, v2, n)},
        {"id": "comb",  "label": "2→3 Combustione",  "colore": "#ef4444",
         "punti": isobara_pv(P2, v2, v3, n)},
        {"id": "exp",   "label": "3→4 Espansione",   "colore": "#7c3aed",
         "punti": isentropica_pv(v3, P3, v4, n)},
        {"id": "scar",  "label": "4→1 Scarico",      "colore": "#06b6d4",
         "punti": isocora_pv(v1, P4, P1, n)},
    ]

    return {
        "ts": {
            "tipo": "T-s",
            "x_label": "Entropia relativa s [kJ/kg·K]",
            "y_label": "Temperatura T [°C]",
            "punti": punti_ts,
            "processi": proc_ts,
            "cupola": None,
        },
        "pv": {
            "tipo": "P-v",
            "x_label": "Volume specifico v [L/kg]",
            "y_label": "Pressione P [bar]",
            "punti": punti_pv,
            "processi": proc_pv,
            "cupola": None,
        }
    }


# ── TEST ──────────────────────────────────────────────────────
if __name__ == "__main__":
    import json

    print("── Rankine T-s ──")
    r = diagramma_rankine()
    print(f"  Punti: {[p['label'] for p in r['punti']]}")
    print(f"  Processi: {[p['id'] for p in r['processi']]}")
    print(f"  Cupola liq: {len(r['cupola']['liq'])} punti")

    print("\n── Brayton T-s ──")
    b = diagramma_brayton()
    print(f"  Punti: {[p['label'][:20] for p in b['punti']]}")

    print("\n── Otto T-s + P-v ──")
    o = diagramma_otto()
    print(f"  T-s punti: {[p['label'] for p in o['ts']['punti']]}")
    print(f"  P-v punti: {[p['label'] for p in o['pv']['punti']]}")
