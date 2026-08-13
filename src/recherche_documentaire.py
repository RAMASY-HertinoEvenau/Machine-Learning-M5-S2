from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .utilitaires import normaliser_texte, tokeniser


@dataclass
class PassagePertinent:
    id_source: str
    titre: str
    extrait: str
    score: float
    chemin: str


class RechercheDocumentaire:
    def __init__(self, dossier_base_connaissances: Path) -> None:
        self.dossier_base_connaissances = dossier_base_connaissances
        self.documents = self._charger_documents()

    def _charger_documents(self) -> list[dict]:
        documents = []
        for chemin in sorted(self.dossier_base_connaissances.glob("*.md")):
            contenu = chemin.read_text(encoding="utf-8")
            titre = contenu.splitlines()[0].lstrip("# ").strip() if contenu.splitlines() else chemin.stem
            identifiant = chemin.stem.upper()
            documents.append(
                {
                    "id": identifiant,
                    "titre": titre,
                    "contenu": contenu,
                    "chemin": str(chemin),
                }
            )
        return documents

    @staticmethod
    def _score_document(texte_requete: str, document: dict) -> float:
        tokens_requete = set(tokeniser(texte_requete))
        tokens_document = set(tokeniser(document["contenu"]))
        if not tokens_requete or not tokens_document:
            return 0.0
        intersection = tokens_requete.intersection(tokens_document)
        score = len(intersection) / max(len(tokens_requete), 1)
        if document["id"].lower() in normaliser_texte(texte_requete):
            score += 0.25
        return round(min(score, 1.0), 3)

    def rechercher(self, requete: str, nombre_max: int = 3) -> list[PassagePertinent]:
        candidats = []
        for document in self.documents:
            score = self._score_document(requete, document)
            if score <= 0:
                continue

            lignes = [ligne.strip() for ligne in document["contenu"].splitlines() if ligne.strip()]
            extrait = " ".join(lignes[1:4])[:320] if len(lignes) > 1 else document["contenu"][:320]
            candidats.append(
                PassagePertinent(
                    id_source=document["id"],
                    titre=document["titre"],
                    extrait=extrait,
                    score=score,
                    chemin=document["chemin"],
                )
            )

        candidats.sort(key=lambda element: element.score, reverse=True)
        return candidats[:nombre_max]
