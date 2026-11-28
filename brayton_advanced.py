def simula_brayton_rigenerativo(T_ingresso_C=25, T_max_C=1200,
                                 rapporto_compressione=10,
                                 eta_compressore=0.85, eta_turbina=0.88,
                                 efficienza_rigeneratore=0.80):
    """
    Ciclo Brayton con rigeneratore (recuperatore di calore).

    Il rigeneratore preriscalda l'aria compressa usando il calore
    ancora disponibile allo scarico della turbina, riducendo il
    combustibile necessario nella camera di combustione.

    Schema:
      1 → 2  compressore (T_ingresso → T2)
      2 → x  rigeneratore lato freddo (T2 → T_x)
      x → 3  camera di combustione (T_x → T_max)
      3 → 4  turbina (T_max → T4)
      4 → y  rigeneratore lato caldo (T4 → T_y, cedendo calore all'aria)
      y → 1  scarico

    Parametri:
        T_ingresso_C           : Temperatura aria in ingresso [°C]
        T_max_C                : Temperatura massima ciclo [°C]
        rapporto_compressione  : Rapporto di compressione (-)
        eta_compressore        : Rendimento isentropico compressore
        eta_turbina            : Rendimento isentropico turbina
        efficienza_rigeneratore: Efficienza termica rigeneratore (0-1)
                                 ε = (T_x - T2) / (T4 - T2)
    """

    gamma = 1.4
    cp    = 1005  # J/kg·K
    rc    = rapporto_compressione

    T1 = T_ingresso_C + 273.15
    T3 = T_max_C + 273.15

    # ── Compressore ────────────────────────────────────────────
    T2_is = T1 * (rc ** ((gamma - 1) / gamma))
    lav_compressore = cp * (T2_is - T1) / eta_compressore
    T2 = T1 + lav_compressore / cp

    # ── Turbina ────────────────────────────────────────────────
    T4_is = T3 / (rc ** ((gamma - 1) / gamma))
    lav_turbina = eta_turbina * cp * (T3 - T4_is)
    T4 = T3 - lav_turbina / cp

    # ── Rigeneratore ───────────────────────────────────────────
    # Condizione fisicamente necessaria: T4 > T2 (altrimenti il
    # rigeneratore non ha senso; il codice lo gestisce)
    if T4 <= T2:
        # Nessun recupero possibile
        T_x = T2
        calore_recuperato = 0.0
    else:
        # T_x: temperatura aria dopo il rigeneratore (lato freddo)
        T_x = T2 + efficienza_rigeneratore * (T4 - T2)
        calore_recuperato = cp * (T_x - T2)

    # ── Camera di combustione ──────────────────────────────────
    calore_aggiunto = cp * (T3 - T_x)

    # ── Risultati ──────────────────────────────────────────────
    lav_netto  = lav_turbina - lav_compressore
    rendimento = lav_netto / calore_aggiunto * 100

    # Confronto con ciclo Brayton semplice
    from brayton_engine import simula_brayton
    b_base = simula_brayton(T_ingresso_C, T_max_C, rapporto_compressione,
                             eta_compressore, eta_turbina)
    delta_eta = rendimento - b_base["rendimento_%"]

    # Temperatura scarico finale (dopo rigeneratore lato caldo)
    T_y = T4 - efficienza_rigeneratore * (T4 - T2)

    return {
        "rendimento_%":                  round(rendimento, 2),
        "delta_vs_brayton_base_%":       round(delta_eta, 2),
        "lavoro_netto_kJkg":             round(lav_netto / 1000, 2),
        "lavoro_turbina_kJkg":           round(lav_turbina / 1000, 2),
        "lavoro_compressore_kJkg":       round(lav_compressore / 1000, 2),
        "calore_aggiunto_kJkg":          round(calore_aggiunto / 1000, 2),
        "calore_recuperato_kJkg":        round(calore_recuperato / 1000, 2),
        "T2_uscita_compressore_C":       round(T2 - 273.15, 1),
        "T_x_dopo_rigeneratore_C":       round(T_x - 273.15, 1),
        "T4_uscita_turbina_C":           round(T4 - 273.15, 1),
        "T_scarico_finale_C":            round(T_y - 273.15, 1),
        "parametri": {
            "T_ingresso_C":            T_ingresso_C,
            "T_max_C":                 T_max_C,
            "rapporto_compressione":   rapporto_compressione,
            "eta_compressore":         eta_compressore,
            "eta_turbina":             eta_turbina,
            "efficienza_rigeneratore": efficienza_rigeneratore
        }
    }



# ══════════════════════════════════════════════════════════════
#  BRAYTON COMBINATO (intercooling + reheat + rigeneratore)
# ══════════════════════════════════════════════════════════════

def simula_brayton_combinato(T_ingresso_C=25, T_max_C=1300,
                              rapporto_compressione=16,
                              eta_compressore=0.87, eta_turbina=0.89,
                              efficienza_rigeneratore=0.85,
                              T_intercooling_C=None):
    """
    Ciclo Brayton con tre miglioramenti combinati:
      1. Intercooling (raffreddamento intermedio fra due stadi di compressione)
      2. Reheat (risurriscaldamento intermedio fra due turbine)
      3. Rigeneratore (recupero calore scarico turbina LP → aria compressa)

    Questa è la configurazione massima di efficienza per i cicli a gas.
    I due stadi di compressione e di espansione hanno rapporto di pressione
    ottimale sqrt(rc) ciascuno.

    Schema:
      1 → 2   compressore LP (rc_opt)
      2 → 2'  intercooler (raffreddamento a T_ingresso o T_intercooling)
      2'→ 3   compressore HP (rc_opt)
      3 → x   rigeneratore lato freddo
      x → 4   camera di combustione 1 (T_max)
      4 → 5   turbina HP (rc_opt)
      5 → 5'  risurriscaldatore (T_max)
      5'→ 6   turbina LP (rc_opt)
      6 → y   rigeneratore lato caldo
      y → 1   scarico

    Parametri:
        T_ingresso_C          : Temperatura ingresso [°C]
        T_max_C               : Temperatura massima (camera di comb. 1 e 2) [°C]
        rapporto_compressione : Rapporto totale di compressione (-)
        eta_compressore       : Rendimento isentropico compressori
        eta_turbina           : Rendimento isentropico turbine
        efficienza_rigeneratore: Efficienza rigeneratore (0-1)
        T_intercooling_C      : Temperatura dopo intercooler [°C]
                                (default = T_ingresso_C, raffreddamento perfetto)
    """

    gamma = 1.4
    cp    = 1005
    T1    = T_ingresso_C + 273.15
    T4    = T_max_C + 273.15   # ingresso turbina HP
    T5p   = T_max_C + 273.15   # ingresso turbina LP (reheat alla stessa T)

    # Rapporto di pressione ottimale per ogni stadio
    rc_tot = rapporto_compressione
    rc_s   = rc_tot ** 0.5     # sqrt per due stadi uguali

    # Temperatura dopo intercooling
    T_ic = (T_intercooling_C + 273.15) if T_intercooling_C is not None else T1

    # ── Compressore LP ────────────────────────────────────────
    T2_is = T1 * (rc_s ** ((gamma - 1) / gamma))
    lav_c_LP = cp * (T2_is - T1) / eta_compressore
    T2 = T1 + lav_c_LP / cp

    # ── Intercooler ───────────────────────────────────────────
    T2p = T_ic  # raffreddamento a T_ic

    # ── Compressore HP ────────────────────────────────────────
    T3_is = T2p * (rc_s ** ((gamma - 1) / gamma))
    lav_c_HP = cp * (T3_is - T2p) / eta_compressore
    T3 = T2p + lav_c_HP / cp

    # ── Turbina HP ────────────────────────────────────────────
    T5_is = T4 / (rc_s ** ((gamma - 1) / gamma))
    lav_t_HP = eta_turbina * cp * (T4 - T5_is)
    T5 = T4 - lav_t_HP / cp

    # ── Turbina LP ────────────────────────────────────────────
    T6_is = T5p / (rc_s ** ((gamma - 1) / gamma))
    lav_t_LP = eta_turbina * cp * (T5p - T6_is)
    T6 = T5p - lav_t_LP / cp

    # ── Rigeneratore ──────────────────────────────────────────
    lav_c_tot = lav_c_LP + lav_c_HP
    lav_t_tot = lav_t_HP + lav_t_LP

    if T6 > T3:
        T_x = T3 + efficienza_rigeneratore * (T6 - T3)
        calore_recuperato = cp * (T_x - T3)
    else:
        T_x = T3
        calore_recuperato = 0.0

    # ── Camere di combustione ─────────────────────────────────
    calore_cc1 = cp * (T4 - T_x)     # sorgente 1 (prima turbina HP)
    calore_cc2 = cp * (T5p - T5)     # reheat (risurriscaldamento)
    calore_totale = calore_cc1 + calore_cc2

    # ── Risultati ─────────────────────────────────────────────
    lav_netto  = lav_t_tot - lav_c_tot
    rendimento = lav_netto / calore_totale * 100

    # Confronto con Brayton semplice (stesso rc)
    from brayton_engine import simula_brayton
    b_base = simula_brayton(T_ingresso_C, T_max_C, rapporto_compressione,
                             eta_compressore, eta_turbina)
    delta_eta = rendimento - b_base["rendimento_%"]

    T_scarico_finale = T6 - efficienza_rigeneratore * (T6 - T3) if T6 > T3 else T6

    return {
        "rendimento_%":                  round(rendimento, 2),
        "delta_vs_brayton_base_%":       round(delta_eta, 2),
        "lavoro_netto_kJkg":             round(lav_netto / 1000, 2),
        "lavoro_turbine_kJkg":           round(lav_t_tot / 1000, 2),
        "lavoro_compressori_kJkg":       round(lav_c_tot / 1000, 2),
        "calore_cc1_kJkg":               round(calore_cc1 / 1000, 2),
        "calore_reheat_kJkg":            round(calore_cc2 / 1000, 2),
        "calore_recuperato_kJkg":        round(calore_recuperato / 1000, 2),
        "T3_uscita_compressori_C":       round(T3 - 273.15, 1),
        "T_x_dopo_rigeneratore_C":       round(T_x - 273.15, 1),
        "T5_uscita_turbina_HP_C":        round(T5 - 273.15, 1),
        "T6_uscita_turbina_LP_C":        round(T6 - 273.15, 1),
        "T_scarico_finale_C":            round(T_scarico_finale - 273.15, 1),
        "parametri": {
            "T_ingresso_C":            T_ingresso_C,
            "T_max_C":                 T_max_C,
            "rapporto_compressione":   rapporto_compressione,
            "eta_compressore":         eta_compressore,
            "eta_turbina":             eta_turbina,
            "efficienza_rigeneratore": efficienza_rigeneratore
        }
    }


# ── TEST ──────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 52)
    print("  BRAYTON CON RIGENERATORE")
    print("=" * 52)
    r = simula_brayton_rigenerativo()
    for k, v in r.items():
        if k != "parametri":
            print(f"  {k:<42}: {v}")

    # Sensibilità all'efficienza del rigeneratore
    print("\n── Effetto dell'efficienza rigeneratore ──")
    for eps in [0.0, 0.5, 0.70, 0.80, 0.90]:
        r = simula_brayton_rigenerativo(efficienza_rigeneratore=eps)
        print(f"  ε = {eps:.0%}  → rendimento: {r['rendimento_%']} %  "
              f"(Δ vs base: {r['delta_vs_brayton_base_%']:+.1f}%)")
