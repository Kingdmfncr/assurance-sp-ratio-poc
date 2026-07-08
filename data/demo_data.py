"""Donnees demo — portefeuille assurance simule. Aucune donnee reelle."""
import random
from datetime import date, timedelta

import pandas as pd

random.seed(11)

BRANCHES = ["Auto", "Habitation (MRH)", "Sante", "RC Professionnelle", "Prevoyance"]

# Ratio S/P cible par branche (equilibre technique ~ 65-75% selon la branche)
_SP_CIBLE = {"Auto": 0.72, "Habitation (MRH)": 0.58, "Sante": 0.85, "RC Professionnelle": 0.62, "Prevoyance": 0.55}


def generate_mensuel(mois: int = 24) -> pd.DataFrame:
    today = date.today()
    rows = []
    for branche in BRANCHES:
        primes_base = random.randint(80_000, 420_000)
        cible = _SP_CIBLE[branche]
        for m in range(mois, 0, -1):
            mois_date = (today.replace(day=1) - timedelta(days=30 * m))
            primes = int(primes_base * random.uniform(0.92, 1.08) * (1 + (mois - m) * 0.004))
            sp_reel = max(0.25, min(1.35, cible + random.uniform(-0.12, 0.15)))
            sinistres = int(primes * sp_reel)
            nb_contrats = int(primes / random.randint(280, 900))
            nb_sinistres = int(nb_contrats * random.uniform(0.04, 0.22))
            rows.append({
                "mois": mois_date.strftime("%Y-%m"),
                "branche": branche,
                "primes_encaissees": primes,
                "sinistres_payes": sinistres,
                "ratio_sp": round(sp_reel, 3),
                "cible_sp": cible,
                "nb_contrats": nb_contrats,
                "nb_sinistres": nb_sinistres,
            })
    return pd.DataFrame(rows)


def simulate_tarification(df_branche: pd.DataFrame, hausse_prime_pct: float) -> dict:
    """Simulation simple : impact d'une hausse/baisse de tarif sur le ratio S/P,
    en supposant une elasticite de la sinistralite quasi nulle a court terme
    (hypothese standard pour une simulation de premiere approche)."""
    primes_actuelles = df_branche["primes_encaissees"].sum()
    sinistres_actuels = df_branche["sinistres_payes"].sum()
    sp_actuel = sinistres_actuels / primes_actuelles if primes_actuelles else 0

    primes_simulees = primes_actuelles * (1 + hausse_prime_pct / 100)
    sp_simule = sinistres_actuels / primes_simulees if primes_simulees else 0

    return {
        "primes_actuelles": primes_actuelles,
        "primes_simulees": primes_simulees,
        "sp_actuel": sp_actuel,
        "sp_simule": sp_simule,
        "delta_sp_points": (sp_simule - sp_actuel) * 100,
    }
