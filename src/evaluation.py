from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from .assistant import charger_scenarios_demo, traiter_ticket


BASE_DIR = Path(__file__).resolve().parent.parent
CHEMIN_RESULTATS = BASE_DIR / "data" / "resultats_evaluation.json"


def evaluer_prototype() -> dict:
    scenarios = charger_scenarios_demo()
    resultats = []
    total = 0
    score = 0

    for scenario in scenarios:
        total += 1
        resultat = traiter_ticket(scenario["texte"], validation_humaine=True)
        attendu = scenario["attendu"]
        exact = int(
            resultat["categorie"] == attendu["categorie"]
            and resultat["decision_finale"] == attendu["decision"]
        )
        score += exact
        resultats.append(
            {
                "nom": scenario["nom"],
                "attendu": attendu,
                "obtenu": {
                    "categorie": resultat["categorie"],
                    "priorite": resultat["priorite"],
                    "decision": resultat["decision_finale"],
                },
                "exact": bool(exact),
            }
        )

    resume = {
        "date": datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "score_global": round(score / max(total, 1), 3),
        "nombre_scenarios": total,
        "resultats": resultats,
    }
    CHEMIN_RESULTATS.parent.mkdir(parents=True, exist_ok=True)
    with CHEMIN_RESULTATS.open("w", encoding="utf-8") as flux:
        json.dump(resume, flux, ensure_ascii=False, indent=2)
    return resume
