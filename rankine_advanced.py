from CoolProp.CoolProp import PropsSI


# ══════════════════════════════════════════════════════════════
#  RANKINE CON RISURRISCALDAMENTO (Reheat)
# ══════════════════════════════════════════════════════════════

def simula_rankine_reheat(P_caldaia_bar=120, T_vapore_C=540,
                           P_reheat_bar=20, T_reheat_C=540,
                           P_condensatore_bar=0.05,
                           eta_turbina=0.87, eta_pompa=0.82):
    """
    Ciclo Rankine con risurriscaldamento (reheat a due stadi).

    Schema:
      1 → 2  pompa (liquido saturo → alta pressione)
      2 → 3  caldaia (riscaldamento + surriscaldamento)
      3 → 4  turbina HP (espansione fino a P_reheat)
      4 → 5  risurriscaldatore (riscaldamento a P_reheat)
      5 → 6  turbina LP (espansione fino a P_cond)
      6 → 1  condensatore

    Parametri:
        P_caldaia_bar      : Pressione caldaia [bar]
        T_vapore_C         : Temperatura vapore HP [°C]
        P_reheat_bar       : Pressione di risurriscaldamento [bar]
        T_reheat_C         : Temperatura dopo risurriscaldamento [°C]
        P_condensatore_bar : Pressione condensatore [bar]
        eta_turbina        : Rendimento isentropico turbine
        eta_pompa          : Rendimento isentropico pompa
    """

    P_cald  = P_caldaia_bar * 1e5
    P_rh    = P_reheat_bar  * 1e5
    P_cond  = P_condensatore_bar * 1e5
    T3      = T_vapore_C + 273.15
    T5      = T_reheat_C + 273.15

    # Punto 1 — liquido saturo uscita condensatore
    h1 = PropsSI('H', 'P', P_cond, 'Q', 0, 'Water')
    v1 = 1 / PropsSI('D', 'P', P_cond, 'Q', 0, 'Water')

    # Punto 2 — uscita pompa
    lav_pompa = v1 * (P_cald - P_cond) / eta_pompa
    h2 = h1 + lav_pompa

    # Punto 3 — vapore HP surriscaldato
    h3 = PropsSI('H', 'P', P_cald, 'T', T3, 'Water')
    s3 = PropsSI('S', 'P', P_cald, 'T', T3, 'Water')

    # Punto 4 — uscita turbina HP
    h4_is = PropsSI('H', 'P', P_rh, 'S', s3, 'Water')
    h4    = h3 - eta_turbina * (h3 - h4_is)

    # Punto 5 — dopo risurriscaldamento
    h5 = PropsSI('H', 'P', P_rh, 'T', T5, 'Water')
    s5 = PropsSI('S', 'P', P_rh, 'T', T5, 'Water')

    # Punto 6 — uscita turbina LP
    h6_is = PropsSI('H', 'P', P_cond, 'S', s5, 'Water')
    h6    = h5 - eta_turbina * (h5 - h6_is)

    # Qualità vapore uscita turbina LP (controllo cavitazione)
    x6 = PropsSI('Q', 'P', P_cond, 'H', h6, 'Water')

    # Bilanci energetici
    lav_turbina_HP   = h3 - h4
    lav_turbina_LP   = h5 - h6
    lav_turbina_tot  = lav_turbina_HP + lav_turbina_LP
    calore_caldaia   = h3 - h2
    calore_reheat    = h5 - h4
    calore_totale    = calore_caldaia + calore_reheat
    lav_netto        = lav_turbina_tot - lav_pompa
    rendimento       = lav_netto / calore_totale * 100

    # Confronto con Rankine semplice (stesse condizioni HP)
    from rankine_engine import simula_rankine
    r_base = simula_rankine(P_caldaia_bar, T_vapore_C, P_condensatore_bar,
                            eta_turbina, eta_pompa)
    delta_eta = rendimento - r_base["rendimento_%"]

    return {
        "rendimento_%":               round(rendimento, 2),
        "delta_vs_rankine_base_%":    round(delta_eta, 2),
        "lavoro_netto_kJkg":          round(lav_netto / 1000, 2),
        "lavoro_turbina_HP_kJkg":     round(lav_turbina_HP / 1000, 2),
        "lavoro_turbina_LP_kJkg":     round(lav_turbina_LP / 1000, 2),
        "lavoro_pompa_kJkg":          round(lav_pompa / 1000, 2),
        "calore_caldaia_kJkg":        round(calore_caldaia / 1000, 2),
        "calore_reheat_kJkg":         round(calore_reheat / 1000, 2),
        "titolo_uscita_turbina_LP":   round(x6, 4),
        "parametri": {
            "P_caldaia_bar":       P_caldaia_bar,
            "T_vapore_C":          T_vapore_C,
            "P_reheat_bar":        P_reheat_bar,
            "T_reheat_C":          T_reheat_C,
            "P_condensatore_bar":  P_condensatore_bar,
            "eta_turbina":         eta_turbina,
            "eta_pompa":           eta_pompa
        }
    }


# ══════════════════════════════════════════════════════════════
#  RANKINE CON RIGENERATORE (Feedwater Heater aperto)
# ══════════════════════════════════════════════════════════════

def simula_rankine_rigenerativo(P_caldaia_bar=80, T_vapore_C=450,
                                 P_estrazione_bar=5,
                                 P_condensatore_bar=0.08,
                                 eta_turbina=0.85, eta_pompa=0.80):
    """
    Ciclo Rankine rigenerativo con feedwater heater aperto (un'estrazione).

    Schema:
      1 → 2   pompa LP (condensatore → P_estrazione)
      2+6 → 3 mixer nel FWH (liquido LP + vapore estratto)
      3 → 4   pompa HP (P_estrazione → P_caldaia)
      4 → 5   caldaia
      5 → 6   turbina HP (estrazione a P_estrazione)
      5 → 7   turbina LP (resto del vapore fino a P_cond)
      7 → 1   condensatore

    Parametri:
        P_caldaia_bar     : Pressione caldaia [bar]
        T_vapore_C        : Temperatura vapore surriscaldato [°C]
        P_estrazione_bar  : Pressione di estrazione per il FWH [bar]
        P_condensatore_bar: Pressione condensatore [bar]
        eta_turbina       : Rendimento isentropico turbine
        eta_pompa         : Rendimento isentropico pompe
    """

    P_cald  = P_caldaia_bar * 1e5
    P_ext   = P_estrazione_bar * 1e5
    P_cond  = P_condensatore_bar * 1e5
    T5      = T_vapore_C + 273.15

    # ── Punto 1: liquido saturo uscita condensatore ────────────
    h1 = PropsSI('H', 'P', P_cond, 'Q', 0, 'Water')
    v1 = 1 / PropsSI('D', 'P', P_cond, 'Q', 0, 'Water')

    # ── Punto 2: uscita pompa LP ───────────────────────────────
    lav_pompa_LP = v1 * (P_ext - P_cond) / eta_pompa
    h2 = h1 + lav_pompa_LP

    # ── Punto 5: vapore surriscaldato uscita caldaia ───────────
    h5 = PropsSI('H', 'P', P_cald, 'T', T5, 'Water')
    s5 = PropsSI('S', 'P', P_cald, 'T', T5, 'Water')

    # ── Punto 6: estrazione turbina HP ────────────────────────
    h6_is = PropsSI('H', 'P', P_ext, 'S', s5, 'Water')
    h6    = h5 - eta_turbina * (h5 - h6_is)

    # ── Punto 7: uscita turbina LP ────────────────────────────
    h7_is = PropsSI('H', 'P', P_cond, 'S', s5, 'Water')
    h7    = h5 - eta_turbina * (h5 - h7_is)

    # ── Punto 3: liquido saturo nel FWH (pressione P_ext) ─────
    h3 = PropsSI('H', 'P', P_ext, 'Q', 0, 'Water')
    v3 = 1 / PropsSI('D', 'P', P_ext, 'Q', 0, 'Water')

    # ── Frazione di vapore estratta (bilancio FWH) ─────────────
    # y * h6 + (1-y) * h2 = h3  →  y = (h3 - h2) / (h6 - h2)
    y = (h3 - h2) / (h6 - h2)

    # ── Punto 4: uscita pompa HP ───────────────────────────────
    lav_pompa_HP = v3 * (P_cald - P_ext) / eta_pompa
    h4 = h3 + lav_pompa_HP

    # ── Bilanci energetici (riferiti a 1 kg turbina) ───────────
    calore_caldaia  = h5 - h4
    lav_turbina_HP  = h5 - h6                        # per kg estratto (y)
    lav_turbina_LP  = (1 - y) * (h6 - h7)            # solo la quota (1-y)

    # Correzione: tutta la portata vale 1 kg nella turbina HP
    lav_turbina_HP_tot = (h5 - h6) * y + (h5 - h7) * (1 - y)
    # oppure con formula diretta:
    lav_turbina_tot = (h5 - h6) + (1 - y) * (h6 - h7)
    lav_pompa_tot   = lav_pompa_HP + (1 - y) * lav_pompa_LP
    lav_netto       = lav_turbina_tot - lav_pompa_tot
    rendimento      = lav_netto / calore_caldaia * 100

    # Confronto con Rankine semplice
    from rankine_engine import simula_rankine
    r_base = simula_rankine(P_caldaia_bar, T_vapore_C, P_condensatore_bar,
                            eta_turbina, eta_pompa)
    delta_eta = rendimento - r_base["rendimento_%"]

    return {
        "rendimento_%":              round(rendimento, 2),
        "delta_vs_rankine_base_%":   round(delta_eta, 2),
        "lavoro_netto_kJkg":         round(lav_netto / 1000, 2),
        "lavoro_turbina_kJkg":       round(lav_turbina_tot / 1000, 2),
        "lavoro_pompe_kJkg":         round(lav_pompa_tot / 1000, 2),
        "calore_caldaia_kJkg":       round(calore_caldaia / 1000, 2),
        "frazione_estratta_y":       round(y, 4),
        "parametri": {
            "P_caldaia_bar":       P_caldaia_bar,
            "T_vapore_C":          T_vapore_C,
            "P_estrazione_bar":    P_estrazione_bar,
            "P_condensatore_bar":  P_condensatore_bar,
            "eta_turbina":         eta_turbina,
            "eta_pompa":           eta_pompa
        }
    }



# ── TEST ──────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 50)
    print("  RANKINE CON RISURRISCALDAMENTO")
    print("=" * 50)
    r = simula_rankine_reheat()
    for k, v in r.items():
        if k != "parametri":
            print(f"  {k:<40}: {v}")

    print("\n" + "=" * 50)
    print("  RANKINE RIGENERATIVO (FWH aperto)")
    print("=" * 50)
    r2 = simula_rankine_rigenerativo()
    for k, v in r2.items():
        if k != "parametri":
            print(f"  {k:<40}: {v}")
