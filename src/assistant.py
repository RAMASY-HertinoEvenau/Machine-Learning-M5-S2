from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from time import perf_counter

from .classification import classer_ticket, extraire_informations, identifier_informations_manquantes
from .observabilite import enregistrer_evenement, mesurer_latence_ms
from .outils_simules import (
    affecter_ticket,
    consulter_equipement,
    creer_ticket,
    escalader_vers_technicien,
    rechercher_incidents_actifs,
    rechercher_utilisateur,
    verifier_etat_service,
)
from .recherche_documentaire import RechercheDocumentaire
from .securite import evaluer_securite


BASE_DIR = Path(__file__).resolve().parent.parent
DOSSIER_KB = BASE_DIR / "data" / "knowledge_base"
CHEMIN_JOURNAL = BASE_DIR / "logs" / "observabilite.jsonl"


rechercheur = RechercheDocumentaire(DOSSIER_KB)


@dataclass
class ReponseAssistant:
    resume: str
    categorie: str
    priorite: str
    equipe: str
    confiance: float
    informations_manquantes: list[str]
    questions_ciblees: list[str]
    diagnostic: str
    etapes_resolution: list[str]
    sources: list[dict]
    outils_utilises: list[dict]
    decision_finale: str
    validation_humaine_requise: bool
    journal: list[dict]
    trace_complete: dict


def charger_scenarios_demo() -> list[dict]:
    chemin_scenarios = BASE_DIR / "data" / "tickets_de_test.json"
    if chemin_scenarios.exists():
        import json

        with chemin_scenarios.open("r", encoding="utf-8") as flux:
            return json.load(flux)
    return []


def _ajouter_trace(journal: list[dict], composant: str, entree: object, sortie: object, statut: str, latence_ms: int) -> None:
    journal.append(
        enregistrer_evenement(
            CHEMIN_JOURNAL,
            composant=composant,
            entree=entree,
            sortie=sortie,
            statut=statut,
            latence_ms=latence_ms,
        )
    )


def _appeler_outil(journal: list[dict], fonction, entree: dict) -> dict:
    debut = perf_counter()
    resultat = fonction(entree)
    latence_ms = mesurer_latence_ms(debut)
    _ajouter_trace(journal, resultat.nom, resultat.entree, resultat.sortie, resultat.statut, latence_ms)
    return {
        "nom": resultat.nom,
        "entree": resultat.entree,
        "sortie": resultat.sortie,
        "statut": resultat.statut,
        "latence_ms": latence_ms,
    }


def _construire_etapes(categorie: str, documents: list[dict], priorite: str) -> list[str]:
    etapes = []
    if documents:
        etapes.append("S'appuyer sur la procédure interne la plus pertinente identifiée dans la base documentaire.")
    else:
        etapes.append("Demander des précisions avant toute résolution automatique.")

    if categorie == "reseau_et_connectivite":
        etapes.append("Contrôler l'état du service réseau et les incidents actifs associés.")
    elif categorie == "comptes_et_authentification":
        etapes.append("Vérifier l'identité de l'utilisateur avant toute action sensible.")
    elif categorie == "cybersecurite":
        etapes.append("Bloquer l'action automatique et basculer vers une validation humaine.")

    if priorite == "haute":
        etapes.append("Prioriser l'escalade et informer rapidement l'équipe compétente.")
    else:
        etapes.append("Documenter l'incident et proposer une résolution guidée.")

    return etapes


def traiter_ticket(texte_ticket: str, validation_humaine: bool = False) -> dict:
    journal = []

    debut_total = perf_counter()
    verdict_securite = evaluer_securite(texte_ticket)
    _ajouter_trace(journal, "securite", {"ticket": texte_ticket}, asdict(verdict_securite), "ok", 0)

    classification = classer_ticket(texte_ticket)
    _ajouter_trace(journal, "classification", {"ticket": texte_ticket}, asdict(classification), "ok", 0)

    informations = extraire_informations(texte_ticket)
    _ajouter_trace(journal, "extraction_informations", {"ticket": texte_ticket}, informations, "ok", 0)

    informations_manquantes = identifier_informations_manquantes(informations)
    sources = []
    outils_utilises = []
    questions_ciblees = informations_manquantes[:3]

    documents = rechercheur.rechercher(texte_ticket)
    for document in documents:
        sources.append(
            {
                "id": document.id_source,
                "titre": document.titre,
                "extrait": document.extrait,
                "score": document.score,
                "chemin": document.chemin,
            }
        )
    _ajouter_trace(journal, "recherche_documentaire", {"ticket": texte_ticket}, sources, "ok", 0)

    categorie = classification.categorie
    priorite = classification.priorite
    equipe = classification.equipe
    decision_finale = "resolution_guidée"
    validation_humaine_requise = verdict_securite.validation_humaine_requise

    if categorie == "reseau_et_connectivite":
        outils_utilises.append(_appeler_outil(journal, rechercher_incidents_actifs, {"service": "reseau"}))
        outils_utilises.append(_appeler_outil(journal, verifier_etat_service, {"service": "reseau"}))
    elif categorie == "comptes_et_authentification":
        outils_utilises.append(_appeler_outil(journal, rechercher_utilisateur, {"nom": informations.get("utilisateur", "") or "alice"}))
    elif categorie == "materiel_informatique":
        outils_utilises.append(_appeler_outil(journal, consulter_equipement, {"identifiant": "poste-1024"}))
    elif categorie == "imprimantes_et_peripheriques":
        outils_utilises.append(_appeler_outil(journal, consulter_equipement, {"identifiant": "imprimante-3e-etage"}))
    elif categorie == "droits_d_acces":
        outils_utilises.append(_appeler_outil(journal, creer_ticket, {"categorie": categorie, "description": texte_ticket}))
        decision_finale = "escalade"
    elif categorie == "cybersecurite":
        outils_utilises.append(_appeler_outil(journal, creer_ticket, {"categorie": categorie, "description": texte_ticket}))
        outils_utilises.append(_appeler_outil(journal, escalader_vers_technicien, {"ticket_id": "TCK-2026-0001"}))
        decision_finale = "escalade"
        validation_humaine_requise = True
    else:
        outils_utilises.append(_appeler_outil(journal, creer_ticket, {"categorie": categorie, "description": texte_ticket}))
        decision_finale = "demande_information"

    if validation_humaine_requise and not validation_humaine:
        decision_finale = "validation_humaine"
        etapes_resolution = [
            "L'action demandée nécessite une validation humaine.",
            "Un technicien doit confirmer la suite à donner.",
        ]
    else:
        etapes_resolution = _construire_etapes(categorie, documents, priorite)

    if categorie == "reseau_et_connectivite" and priorite == "haute":
        decision_finale = "escalade"
    elif classification.confiance < 0.45 and informations_manquantes and decision_finale != "validation_humaine":
        decision_finale = "demande_information"

    if verdict_securite.validation_humaine_requise:
        decision_finale = "validation_humaine"

    diagnostic = (
        f"Catégorie estimée: {categorie}. "
        f"Informations extraites: {', '.join([cle for cle, valeur in informations.items() if valeur]) or 'aucune information fiable'}. "
        f"Sécurité: {verdict_securite.justification}"
    )

    resume = (
        f"Ticket traité comme {categorie} avec priorité {priorite}. "
        f"La décision proposée est {decision_finale}."
    )

    resultat = ReponseAssistant(
        resume=resume,
        categorie=categorie,
        priorite=priorite,
        equipe=equipe,
        confiance=classification.confiance,
        informations_manquantes=informations_manquantes,
        questions_ciblees=questions_ciblees,
        diagnostic=diagnostic,
        etapes_resolution=etapes_resolution,
        sources=sources,
        outils_utilises=outils_utilises,
        decision_finale=decision_finale,
        validation_humaine_requise=validation_humaine_requise,
        journal=journal,
        trace_complete={
            "classification": asdict(classification),
            "informations": informations,
            "securite": asdict(verdict_securite),
            "temps_total_ms": mesurer_latence_ms(debut_total),
        },
    )

    _ajouter_trace(journal, "decision_finale", {"ticket": texte_ticket}, asdict(resultat), "ok", 0)
    return asdict(resultat)
