from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter


def maintenant_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def mesurer_latence_ms(debut: float) -> int:
    return int((perf_counter() - debut) * 1000)


def enregistrer_evenement(
    chemin_journal: Path,
    composant: str,
    entree: object,
    sortie: object,
    statut: str,
    latence_ms: int,
) -> dict:
    chemin_journal.parent.mkdir(parents=True, exist_ok=True)
    entree_journal = {
        "horodatage": maintenant_iso(),
        "composant": composant,
        "entree": entree,
        "sortie": sortie,
        "statut": statut,
        "latence_ms": latence_ms,
    }
    with chemin_journal.open("a", encoding="utf-8") as flux:
        flux.write(json.dumps(entree_journal, ensure_ascii=False) + "\n")
    return entree_journal


def charger_journal(chemin_journal: Path) -> list[dict]:
    if not chemin_journal.exists():
        return []

    journaux = []
    with chemin_journal.open("r", encoding="utf-8") as flux:
        for ligne in flux:
            ligne = ligne.strip()
            if ligne:
                journaux.append(json.loads(ligne))
    return journaux
