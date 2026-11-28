from CoolProp.CoolProp import PropsSI

def simula_brayton(T_ingresso_C=12, T_max_C=1200,
                   rapporto_compressione=18,
                   eta_compressore=0.85, eta_turbina=0.88):
    """
    Simula il ciclo Brayton (impianto a gas) con aria.

    Parametri:
        T_ingresso_C          : Temperatura aria in ingresso [°C]
        T_max_C               : Temperatura massima ciclo [°C]
        rapporto_compressione : Rapporto di compressione (-)
        eta_compressore       : Rendimento compressore (0-1)
        eta_turbina           : Rendimento turbina (0-1)
    """

    # Conversione in Kelvin
    T1 = T_ingresso_C + 273.15
    T3 = T_max_C + 273.15
    rc = rapporto_compressione

    # Proprietà aria (gamma e cp medi)
    gamma = 1.4
    cp    = 1005  # J/kg·K

    # Punto 1 → 2: compressione isentropica
    T2_ideale = T1 * (rc ** ((gamma - 1) / gamma))
    lavoro_compressore = cp * (T2_ideale - T1) / eta_compressore
    T2 = T1 + lavoro_compressore / cp

    # Punto 2 → 3: combustione (aggiunta calore)
    calore_aggiunto = cp * (T3 - T2)

    # Punto 3 → 4: espansione in turbina
    T4_ideale = T3 / (rc ** ((gamma - 1) / gamma))
    lavoro_turbina = eta_turbina * cp * (T3 - T4_ideale)
    T4 = T3 - lavoro_turbina / cp

    # Risultati
    lavoro_netto = lavoro_turbina - lavoro_compressore
    rendimento   = lavoro_netto / calore_aggiunto * 100

    return {
        "rendimento_%":            round(rendimento, 2),
        "lavoro_netto_kJkg":       round(lavoro_netto / 1000, 2),
        "lavoro_turbina_kJkg":     round(lavoro_turbina / 1000, 2),
        "lavoro_compressore_kJkg": round(lavoro_compressore / 1000, 2),
        "calore_aggiunto_kJkg":    round(calore_aggiunto / 1000, 2),
        "T2_uscita_compressore_C": round(T2 - 273.15, 1),
        "T4_uscita_turbina_C":     round(T4 - 273.15, 1),
        "parametri": {
            "T_ingresso_C":          T_ingresso_C,
            "T_max_C":               T_max_C,
            "rapporto_compressione": rapporto_compressione,
            "eta_compressore":       eta_compressore,
            "eta_turbina":           eta_turbina
        }
    }


# ── TEST ──────────────────────────────────────────────────
if __name__ == "__main__":
    risultati = simula_brayton(
        T_ingresso_C=25,
        T_max_C=1200,
        rapporto_compressione=10
    )

    print("=" * 45)
    print("      SIMULATORE CICLO BRAYTON v0.1")
    print("=" * 45)
    for chiave, valore in risultati.items():
        if chiave != "parametri":
            print(f"  {chiave:<35}: {valore}")
    print("=" * 45)

    # Sensibilità al rapporto di compressione
    print("\n── Sensibilità al rapporto di compressione ──")
    for rc in [5, 10, 15, 20, 25]:
        r = simula_brayton(rapporto_compressione=rc)
        print(f"  rc = {rc:>2}  → rendimento: {r['rendimento_%']} %")