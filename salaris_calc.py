#!/usr/bin/env python3
"""
Bruto-Netto Salaris Calculator - Nederland (belastingjaar 2026 en 2027)
- 2027: Cijferbijlage Loonheffingen 2027, uitgave 1, 10 december 2026
- 2026: Bijlage parameterwaarden 2026 (Belastingdienst, januari 2026)

Standaardjaar is het hoogste jaar in PARAMS (nu 2027). De website-index (index.html)
heeft dezelfde parametersets in JS; die twee moeten 1-op-1 gelijk blijven.

Geldig voor: Inwoner Nederland, onder AOW-leeftijd, standaardsituatie (witte tabel)
"""

PARAMS = {
    2026: {
        "A2": 38883, "A3": 78426,
        "B1": 0.3575, "B2": 0.3756, "B3": 0.4950,
        "C2": 13900, "C3": 28752,
        "AHK_MAX": 3115, "AHK_G1": 29736, "AHK_G2": 78426, "AHK_RATE": 0.06398,
        "ARK_G1": 11965, "ARK_G2": 25845, "ARK_G3": 45592, "ARK_G4": 132920,
        "ARK_R1": 0.08324, "ARK_R2": 0.31009, "ARK_R3": 0.01950,
        "ARK_RATE_OUT": 0.06510, "ARK_MAX": 5685, "A2B": 41123,
        "OUK_MAX": 0, "OUK_G1": 0, "OUK_G2": 0, "OUK_RATE": 0.0,
        "IB_S1": 0.0810, "PREMIE_AOW": 0.1790, "PREMIE_ANW": 0.0010,
        "AOWANW_S1": 0.1800, "WLZ_S1": 0.0965,
    },
    2027: {
        "A2": 39337, "A3": 80819,
        "B1": 0.3584, "B2": 0.3802, "B3": 0.4950,
        "C2": 14098.38, "C3": 29869.84,
        "AHK_MAX": 3164, "AHK_G1": 30910, "AHK_G2": 80819, "AHK_RATE": 0.06340,
        "ARK_G1": 12438, "ARK_G2": 26865, "ARK_G3": 47784, "ARK_G4": 136740,
        "ARK_R1": 0.08273, "ARK_R2": 0.30297, "ARK_R3": 0.01869,
        "ARK_RATE_OUT": 0.06510, "ARK_MAX": 5791, "A2B": 41763,
        # Componenten gecombineerd tarief schijf 1: IB 8,19% + AOW 17,90% + Anw 0,10% + Wlz 9,65% = 35,84%
        "OUK_MAX": 0, "OUK_G1": 0, "OUK_G2": 0, "OUK_RATE": 0.0,
        "IB_S1": 0.0819, "PREMIE_AOW": 0.1790, "PREMIE_ANW": 0.0010,
        "AOWANW_S1": 0.1800, "WLZ_S1": 0.0965,
    },
}

DEFAULT_JAAR = max(PARAMS)

# Groene tabel (AOW-leeftijd bereikt): alleen de afwijkende waarden.
# Schijf 1 = IB + Wlz (geen AOW/Anw), helft van de kortingen.
GROEN = {
    2026: {
        "B1": 0.1785, "C2": 6940, "C3": 21792,
        "AHK_MAX": 1556, "AHK_RATE": 0.03195,
        "ARK_R1": 0.04156, "ARK_R2": 0.15483, "ARK_R3": 0.00974,
        "ARK_RATE_OUT": 0.03250, "ARK_MAX": 2840,
        "OUK_MAX": 2067, "OUK_G1": 46002, "OUK_G2": 59782, "OUK_RATE": 0.15000,
        "IB_S1": 0.0810, "PREMIE_AOW": 0.0, "PREMIE_ANW": 0.0010, "WLZ_S1": 0.0965,
    },
    2027: {
        "B1": 0.1794, "C2": 7057.06, "C3": 22828.51,
        "AHK_MAX": 1585, "AHK_RATE": 0.03174,
        "ARK_R1": 0.04142, "ARK_R2": 0.15165, "ARK_R3": 0.00935,
        "ARK_RATE_OUT": 0.03259, "ARK_MAX": 2900,
        "OUK_MAX": 2100, "OUK_G1": 46718, "OUK_G2": 60718, "OUK_RATE": 0.15000,
        "IB_S1": 0.0819, "PREMIE_AOW": 0.0, "PREMIE_ANW": 0.0010, "WLZ_S1": 0.0965,
    },
}


def params_full(jaar=None, tabel="wit"):
    """Volledige parameterset voor een jaar: wit = PARAMS[jaar], groen = PARAMS + GROEN-overrides."""
    p = dict(_p(jaar))
    if tabel == "groen":
        p.update(GROEN[jaar if jaar is not None else DEFAULT_JAAR])
    elif tabel != "wit":
        raise ValueError("tabel moet 'wit' of 'groen' zijn")
    p["AOWANW_S1"] = p["PREMIE_AOW"] + p["PREMIE_ANW"]
    herberekend = (p["ARK_R1"] * p["ARK_G1"]
                   + p["ARK_R2"] * (p["ARK_G2"] - p["ARK_G1"])
                   + p["ARK_R3"] * (p["ARK_G3"] - p["ARK_G2"]))
    if abs(herberekend - p["ARK_MAX"]) > 2:
        raise ValueError(f"ARK_MAX {p['ARK_MAX']} wijkt af van berekende {herberekend:.2f} ({jaar}, {tabel})")
    return p



# Module-constanten van het standaardjaar (voor bestaande imports)
A1 = 0
A2 = PARAMS[DEFAULT_JAAR]["A2"]
A3 = PARAMS[DEFAULT_JAAR]["A3"]
B1 = PARAMS[DEFAULT_JAAR]["B1"]
B2 = PARAMS[DEFAULT_JAAR]["B2"]
B3 = PARAMS[DEFAULT_JAAR]["B3"]
C2 = PARAMS[DEFAULT_JAAR]["C2"]
C3 = PARAMS[DEFAULT_JAAR]["C3"]
IB_S1 = PARAMS[DEFAULT_JAAR]["IB_S1"]
AOWANW_S1 = PARAMS[DEFAULT_JAAR]["AOWANW_S1"]
WLZ_S1 = PARAMS[DEFAULT_JAAR]["WLZ_S1"]
AHK_MAX = PARAMS[DEFAULT_JAAR]["AHK_MAX"]
AHK_G1 = PARAMS[DEFAULT_JAAR]["AHK_G1"]
AHK_G2 = PARAMS[DEFAULT_JAAR]["AHK_G2"]
AHK_RATE = PARAMS[DEFAULT_JAAR]["AHK_RATE"]
ARK_G1 = PARAMS[DEFAULT_JAAR]["ARK_G1"]
ARK_G2 = PARAMS[DEFAULT_JAAR]["ARK_G2"]
ARK_G3 = PARAMS[DEFAULT_JAAR]["ARK_G3"]
ARK_G4 = PARAMS[DEFAULT_JAAR]["ARK_G4"]
ARK_R1 = PARAMS[DEFAULT_JAAR]["ARK_R1"]
ARK_R2 = PARAMS[DEFAULT_JAAR]["ARK_R2"]
ARK_R3 = PARAMS[DEFAULT_JAAR]["ARK_R3"]
ARK_RATE_OUT = PARAMS[DEFAULT_JAAR]["ARK_RATE_OUT"]

# Loonbelastingdeel factoren (voor credit splitsing), standaardjaar
FLB = IB_S1 / B1
FPH = 1.0 - FLB


def _p(jaar=None):
    if jaar is None:
        jaar = DEFAULT_JAAR
    if jaar not in PARAMS:
        raise KeyError(f"Geen parameters voor belastingjaar {jaar}; beschikbaar: {sorted(PARAMS)}")
    return PARAMS[jaar]


def calc_loonheffing(bruto_jaar: float, jaar=None) -> float:
    """
    Bereken gecombineerde loonheffing (IB + premies) op jaarinkomen.
    Standaardsituatie (witte tabel), onder AOW-leeftijd.
    """
    p = _p(jaar)
    L = bruto_jaar
    if L <= p["A2"]:
        return p["B1"] * L
    elif L <= p["A3"]:
        return p["C2"] + p["B2"] * (L - p["A2"])
    else:
        return p["C3"] + p["B3"] * (L - p["A3"])


def calc_ahk(bruto_jaar: float, jaar=None) -> float:
    """
    Bereken Algemene Heffingskorting.
    Onder AOW-leeftijd, standaardsituatie.
    """
    p = _p(jaar)
    L = bruto_jaar
    if L <= p["AHK_G1"]:
        return p["AHK_MAX"]
    elif L <= p["AHK_G2"]:
        return max(0, p["AHK_MAX"] - p["AHK_RATE"] * (L - p["AHK_G1"]))
    else:
        return 0


def calc_ark(bruto_jaar: float, jaar=None) -> float:
    """
    Bereken Arbeidskorting.
    Onder AOW-leeftijd, standaardsituatie.
    """
    p = _p(jaar)
    L = bruto_jaar
    g1, g2, g3, g4 = p["ARK_G1"], p["ARK_G2"], p["ARK_G3"], p["ARK_G4"]
    if L <= 0:
        return 0
    elif L <= g1:
        # Band 1: opbouwpercentage over het hele inkomen
        return p["ARK_R1"] * L
    elif L <= g2:
        # Band 2: band 1 + band 2 over deel boven G1
        return p["ARK_R1"] * g1 + p["ARK_R2"] * (L - g1)
    elif L <= g3:
        # Band 3: opgebouwde ARK + band 3 over deel boven G2
        return p["ARK_R1"] * g1 + p["ARK_R2"] * (g2 - g1) + p["ARK_R3"] * (L - g2)
    elif L < g4:
        # Fase-uit vanaf G3 tot nul bij G4
        max_ark = p["ARK_R1"] * g1 + p["ARK_R2"] * (g2 - g1) + p["ARK_R3"] * (g3 - g2)
        return max(0, max_ark - p["ARK_RATE_OUT"] * (L - g3))
    else:
        return 0


def calc_bruto_netto(bruto_jaar: float, jaar=None) -> dict:
    """
    Volledige bruto-netto berekening (standaardjaar = DEFAULT_JAAR, nu 2027).
    Onder AOW-leeftijd, standaardsituatie (witte tabel).

    Retourneert dict met alle tussenresultaten.
    """
    L = bruto_jaar

    # 1. Gecombineerde loonheffing
    gross_tax = calc_loonheffing(L, jaar)

    # 2. Algemene heffingskorting
    ahk = calc_ahk(L, jaar)

    # 3. Arbeidskorting
    ark = calc_ark(L, jaar)

    # 4. Netto loonheffing (minimum 0)
    net_tax = max(0, gross_tax - ahk - ark)

    # 5. Netto inkomen
    netto = L - net_tax

    # 6. Effectief tarief
    eff_tarief = (net_tax / L * 100) if L > 0 else 0

    return {
        'bruto_jaar': L,
        'loonheffing_bruto_jaar': round(gross_tax, 2),
        'ahk_jaar': round(ahk, 2),
        'ark_jaar': round(ark, 2),
        'loonheffing_netto_jaar': round(net_tax, 2),
        'netto_jaar': round(netto, 2),
        'effectief_tarief': round(eff_tarief, 2),
        # Maandelijks
        'bruto_maand': round(L / 12, 2),
        'loonheffing_netto_maand': round(net_tax / 12, 2),
        'ahk_maand': round(ahk / 12, 2),
        'ark_maand': round(ark / 12, 2),
        'netto_maand': round(netto / 12, 2),
    }


def format_currency(amount: float) -> str:
    """Format bedrag als Euro met 2 decimalen."""
    return f"€{amount:,.2f}".replace(",", "_TEMP_").replace(".", ",").replace("_TEMP_", ".")


def print_berekening(bruto_maand: float, jaar=None):
    """Print een overzichtelijke berekening voor maandelijkse brutoloon."""
    p = _p(jaar)
    jaar = jaar or DEFAULT_JAAR
    L = bruto_maand * 12
    r = calc_bruto_netto(L, jaar)

    print(f"\n{'='*55}")
    print(f"  BRUTO-NETTO BEREKENING {jaar}")
    print(f"  (Inwoner NL, < AOW-leeftijd, standaard)")
    print(f"{'='*55}")
    print(f"  Brutoloon:        {format_currency(r['bruto_maand']):>14} per maand")
    print(f"                   {format_currency(r['bruto_jaar']):>14} per jaar")
    print(f"  ─────────────────────────────────────")
    print(f"  Loonheffing:      {format_currency(r['loonheffing_bruto_jaar']):>14} per jaar")
    print(f"  - AHK:           -{format_currency(r['ahk_jaar']):>13} per jaar")
    print(f"  - ARK:           -{format_currency(r['ark_jaar']):>13} per jaar")
    print(f"  = Netto LH:       {format_currency(r['loonheffing_netto_jaar']):>14} per jaar")
    print(f"  ─────────────────────────────────────")
    print(f"  NETTO:            {format_currency(r['netto_jaar']):>14} per jaar")
    print(f"                   {format_currency(r['netto_maand']):>14} per maand")
    print(f"  Effectief tarief: {r['effectief_tarief']:>13}%")
    print(f"{'='*55}")


if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        try:
            bruto = float(sys.argv[1])
            jaar = int(sys.argv[2]) if len(sys.argv) > 2 else None
            print_berekening(bruto, jaar)
        except ValueError:
            print("Gebruik: python salaris_calc.py <bruto_maand_bedrag> [jaar]")
            print("Voorbeeld: python salaris_calc.py 3000")
    else:
        # Demo met standaard bedragen
        for bm in [1000, 2000, 3000, 4000, 5000, 7000]:
            print_berekening(bm)
