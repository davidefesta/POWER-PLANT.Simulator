import math

def simula_diesel(T_ingresso_C=25, P_ingresso_bar=1.0,
                  rapporto_compressione=18, T_max_C=1500,
                  eta_meccanico=0.90):
    """
    Ciclo Diesel (combustione isobarica a pressione costante).

    Sequenza: 1→2 compressione isentropica, 2→3 combustione isobarica,
              3→4 espansione isentropica, 4→1 scarico isocoro.
    """
    gamma = 1.4
    cp    = 1005   # J/kg·K
    cv    = 718    # J/kg·K
    R     = cp - cv  # ~287 J/kg·K

    T1 = T_ingresso_C + 273.15
    P1 = P_ingresso_bar * 1e5
    T3 = T_max_C + 273.15
    rc = rapporto_compressione

    # Stato 2 — fine compressione isentropica
    T2 = T1 * (rc ** (gamma - 1))
    P2 = P1 * (rc ** gamma)
    v1 = R * T1 / P1
    v2 = v1 / rc

    if T3 <= T2:
        raise ValueError(
            f"T_max ({T_max_C}°C) deve essere > T fine compressione ({T2-273.15:.0f}°C)"
        )

    # Cutoff ratio (rapporto di taglio)
    rco = T3 / T2

    # Stato 3 — fine combustione isobarica
    P3 = P2
    v3 = v2 * rco

    # Stato 4 — fine espansione isentropica 3→4
    # rapporto espansione re = v4/v3 = v1/v3 = rc/rco
    re = rc / rco
    T4 = T3 * ((1.0 / re) ** (gamma - 1))   # = T3 / re^(γ-1)
    P4 = P1 * (T4 / T1)                       # isocora 4→1: P/T = cost
    v4 = v1

    # Bilancio energetico
    calore_aggiunto = cp * (T3 - T2)
    calore_ceduto   = cv * (T4 - T1)
    lavoro_netto_ideale = calore_aggiunto - calore_ceduto
    lavoro_netto_reale  = lavoro_netto_ideale * eta_meccanico

    rendimento_ideale = (
        1 - (1.0 / (rc ** (gamma - 1))) *
        ((rco ** gamma - 1.0) / (gamma * (rco - 1.0)))
    ) * 100
    rendimento_reale = rendimento_ideale * eta_meccanico

    return {
        "rendimento_ideale_%":     round(rendimento_ideale, 2),
        "rendimento_reale_%":      round(rendimento_reale, 2),
        "lavoro_netto_kJkg":       round(lavoro_netto_reale / 1000, 2),
        "calore_aggiunto_kJkg":    round(calore_aggiunto / 1000, 2),
        "calore_ceduto_kJkg":      round(calore_ceduto / 1000, 2),
        "rapporto_cutoff":         round(rco, 3),
        "T2_fine_compressione_C":  round(T2 - 273.15, 1),
        "T3_post_combustione_C":   round(T3 - 273.15, 1),
        "T4_fine_espansione_C":    round(T4 - 273.15, 1),
        "parametri": {
            "T_ingresso_C":          T_ingresso_C,
            "P_ingresso_bar":        P_ingresso_bar,
            "rapporto_compressione": rapporto_compressione,
            "T_max_C":               T_max_C,
            "eta_meccanico":         eta_meccanico,
        }
    }


if __name__ == "__main__":
    r = simula_diesel()
    print("=" * 45)
    print("      SIMULATORE CICLO DIESEL v0.1")
    print("=" * 45)
    for k, v in r.items():
        if k != "parametri":
            print(f"  {k:<35}: {v}")
    print("=" * 45)

    print("\n── Sensibilità al rapporto di compressione ──")
    for rc in [12, 15, 18, 21, 24]:
        res = simula_diesel(rapporto_compressione=rc)
        print(f"  rc = {rc:>2}  → ηideale: {res['rendimento_ideale_%']} %  "
              f"  rco={res['rapporto_cutoff']}")
