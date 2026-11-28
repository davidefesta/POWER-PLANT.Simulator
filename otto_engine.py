def simula_otto(T_ingresso_C=25, P_ingresso_bar=1.0,
                rapporto_compressione=10, T_max_C=2000,
                eta_meccanico=0.90):
    """
    Simula il ciclo Otto (motore a benzina a 4 tempi).

    Parametri:
        T_ingresso_C        : Temperatura aria in ingresso [°C]
        P_ingresso_bar      : Pressione in ingresso [bar]
        rapporto_compressione: Rapporto volumetrico (-)
        T_max_C             : Temperatura massima ciclo [°C] (post combustione)
        eta_meccanico       : Rendimento meccanico (0-1)
    """

    # Proprietà aria
    gamma = 1.4
    cp    = 1005   # J/kg·K
    cv    = 718    # J/kg·K  (cp - R)

    # Conversione in Kelvin
    T1 = T_ingresso_C + 273.15
    T3 = T_max_C + 273.15
    rc = rapporto_compressione

    # Punto 1 → 2: compressione isentropica
    T2 = T1 * (rc ** (gamma - 1))

    # Punto 2 → 3: combustione isocora (a volume costante)
    calore_aggiunto = cv * (T3 - T2)

    # Punto 3 → 4: espansione isentropica
    T4 = T3 / (rc ** (gamma - 1))

    # Punto 4 → 1: scarico isocoro (calore ceduto)
    calore_ceduto = cv * (T4 - T1)

    # Risultati
    lavoro_netto_ideale = calore_aggiunto - calore_ceduto
    lavoro_netto_reale  = lavoro_netto_ideale * eta_meccanico
    rendimento_ideale   = (1 - 1 / (rc ** (gamma - 1))) * 100
    rendimento_reale    = rendimento_ideale * eta_meccanico

    return {
        "rendimento_ideale_%":     round(rendimento_ideale, 2),
        "rendimento_reale_%":      round(rendimento_reale, 2),
        "lavoro_netto_kJkg":       round(lavoro_netto_reale / 1000, 2),
        "calore_aggiunto_kJkg":    round(calore_aggiunto / 1000, 2),
        "calore_ceduto_kJkg":      round(calore_ceduto / 1000, 2),
        "T2_fine_compressione_C":  round(T2 - 273.15, 1),
        "T3_post_combustione_C":   round(T3 - 273.15, 1),
        "T4_fine_espansione_C":    round(T4 - 273.15, 1),
        "parametri": {
            "T_ingresso_C":          T_ingresso_C,
            "P_ingresso_bar":        P_ingresso_bar,
            "rapporto_compressione": rapporto_compressione,
            "T_max_C":               T_max_C,
            "eta_meccanico":         eta_meccanico
        }
    }


# ── TEST ──────────────────────────────────────────────────
if __name__ == "__main__":
    risultati = simula_otto(
        T_ingresso_C=25,
        T_max_C=2000,
        rapporto_compressione=10
    )

    print("=" * 45)
    print("      SIMULATORE CICLO OTTO v0.1")
    print("=" * 45)
    for chiave, valore in risultati.items():
        if chiave != "parametri":
            print(f"  {chiave:<30}: {valore}")
    print("=" * 45)

    # Sensibilità al rapporto di compressione
    print("\n── Sensibilità al rapporto di compressione ──")
    for rc in [6, 8, 10, 12, 14]:
        r = simula_otto(rapporto_compressione=rc)
        print(f"  rc = {rc:>2}  → rendimento reale: {r['rendimento_reale_%']} %")