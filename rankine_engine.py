from CoolProp.CoolProp import PropsSI

def simula_rankine(P_caldaia_bar=50, T_vapore_C=400, 
                   P_condensatore_bar=0.1, eta_turbina=0.85, eta_pompa=0.80):
    """
    Simula il ciclo Rankine con vapore surriscaldato.

    Parametri:
        P_caldaia_bar       : Pressione caldaia [bar]
        T_vapore_C          : Temperatura vapore surriscaldato [°C]
        P_condensatore_bar  : Pressione condensatore [bar]
        eta_turbina         : Rendimento turbina (0-1)
        eta_pompa           : Rendimento pompa (0-1)

    Restituisce:
        dizionario con tutti i risultati principali
    """

    # Conversione unità
    P_cald = P_caldaia_bar * 1e5
    P_cond = P_condensatore_bar * 1e5
    T3     = T_vapore_C + 273.15

    # Punto 1 — liquido saturo uscita condensatore
    h1 = PropsSI('H', 'P', P_cond, 'Q', 0, 'Water')
    v1 = 1 / PropsSI('D', 'P', P_cond, 'Q', 0, 'Water')

    # Punto 2 — uscita pompa
    lav_pompa = (v1 * (P_cald - P_cond)) / eta_pompa
    h2 = h1 + lav_pompa

    # Punto 3 — vapore surriscaldato uscita caldaia
    h3 = PropsSI('H', 'P', P_cald, 'T', T3, 'Water')
    s3 = PropsSI('S', 'P', P_cald, 'T', T3, 'Water')

    # Punto 4 — uscita turbina
    h4_ideale  = PropsSI('H', 'P', P_cond, 'S', s3, 'Water')
    lav_turbina = eta_turbina * (h3 - h4_ideale)
    h4 = h3 - lav_turbina

    # Risultati
    calore_caldaia      = h3 - h2
    calore_condensatore = h4 - h1
    lavoro_netto        = lav_turbina - lav_pompa
    rendimento          = lavoro_netto / calore_caldaia * 100

    return {
        "rendimento_%":          round(rendimento, 2),
        "lavoro_netto_kJkg":     round(lavoro_netto / 1000, 2),
        "lavoro_turbina_kJkg":   round(lav_turbina / 1000, 2),
        "lavoro_pompa_kJkg":     round(lav_pompa / 1000, 2),
        "calore_caldaia_kJkg":   round(calore_caldaia / 1000, 2),
        "calore_ceduto_kJkg":    round(calore_condensatore / 1000, 2),
        "parametri": {
            "P_caldaia_bar":        P_caldaia_bar,
            "T_vapore_C":           T_vapore_C,
            "P_condensatore_bar":   P_condensatore_bar,
            "eta_turbina":          eta_turbina,
            "eta_pompa":            eta_pompa
        }
    }


# ── TEST ──────────────────────────────────────────────────
if __name__ == "__main__":
    risultati = simula_rankine(
        P_caldaia_bar=50,
        T_vapore_C=400,
        P_condensatore_bar=0.1
    )

    print("=" * 45)
    print("      SIMULATORE CICLO RANKINE v0.2")
    print("=" * 45)
    for chiave, valore in risultati.items():
        if chiave != "parametri":
            print(f"  {chiave:<30}: {valore}")
    print("=" * 45)

    # Esempio: confronto a diverse pressioni
    print("\n── Sensibilità alla pressione caldaia ──")
    for p in [30, 50, 80, 120]:
        r = simula_rankine(P_caldaia_bar=p, T_vapore_C=400)
        print(f"  {p} bar → rendimento: {r['rendimento_%']} %")