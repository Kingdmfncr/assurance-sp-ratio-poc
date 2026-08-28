# Playbook — Pilotage du ratio Sinistres/Primes (S/P)

> Guide opératoire structuré en 4 volets (Définitions / Process / Documentation / Templates).
> Projet personnel (POC), données 100% simulées, aucune mission client réelle — voir [`README.md`](README.md).
> **Dernière mise à jour** : 08/08/2026

---

## 1. Définitions

| Terme | Définition |
|---|---|
| **Ratio S/P** | Sinistres versés / Primes encaissées, par branche d'assurance — indicateur central de rentabilité technique |
| **Cible technique** | Seuil de référence du ratio S/P au-delà duquel une branche est jugée non rentable |
| **Simulation tarifaire** | Projection de l'effet d'une hausse de prime sur le ratio S/P, avant décision |

## 2. Process

```mermaid
flowchart LR
    A[Sinistralité mensuelle par branche] --> B[Calcul du ratio S/P]
    B --> C[Comparaison à la cible technique]
    C --> D[Simulation d'impact tarifaire]
```

1. **Collecte** — sinistres et primes par branche, sur 24 mois.
2. **Calcul** — ratio S/P mensuel, par branche.
3. **Comparaison** — écart à la cible technique, identification des branches en dérive.
4. **Simulation** — impact d'une hausse de prime sur le ratio, avant toute décision de tarification.

**Point de décision réutilisable** : simuler l'impact d'une décision *avant* de la prendre, sur les mêmes données que le suivi courant — évite de découvrir l'effet d'une hausse tarifaire après coup, sur les chiffres du mois suivant seulement.

## 3. Documentation

- [`README.md`](README.md) — positionnement, stack, disclaimer POC

## 4. Templates réutilisables

- **`generate_mensuel()`** (`data/demo_data.py`) — pattern de suivi d'un ratio métier dans le temps, transposable à tout indicateur de rentabilité suivi par segment.
- **`simulate_tarification()`** — pattern de simulation what-if isolé du calcul principal (fonction séparée, prend le DataFrame en entrée) : réutilisable pour toute simulation d'impact avant décision.

**Règle de transposition** : pour un cas réel, remplacer les branches d'assurance par les segments réels du client — le calcul de ratio et le pattern de simulation restent identiques.

---

*Gisèle Metouck — Consultante Data Steward & Gouvernance · [GitHub](https://github.com/Kingdmfncr)*
