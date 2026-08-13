from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter

from .observabilite import mesurer_latence_ms


@dataclass
class ResultatOutil:
    nom: str
    entree: dict
    sortie: dict
    statut: str
    latence_ms: int


UTILISATEURS = {
    "alice": {"nom": "Alice Rakoto", "departement": "finance", "statut": "actif"},
    "bob": {"nom": "Bob Ranaivo", "departement": "commercial", "statut": "actif"},
    "carla": {"nom": "Carla Andriam", "departement": "informatique", "statut": "actif"},
}

EQUIPEMENTS = {
    "poste-1024": {"proprietaire": "Alice Rakoto", "etat": "opérationnel", "service": "bureautique"},
    "poste-2048": {"proprietaire": "Bob Ranaivo", "etat": "ralenti", "service": "réseau"},
    "imprimante-3e-etage": {"proprietaire": "Service support", "etat": "incident", "service": "impression"},
}

SERVICES = {
    "reseau": {"etat": "degradé", "salle": "NOC", "message": "Lenteur constatée sur le lien principal."},
    "messagerie": {"etat": "opérationnel", "salle": "Cloud", "message": "Service nominal."},
    "impression": {"etat": "incident", "salle": "Bureautique", "message": "Deux imprimantes sont en panne."},
}

INCIDENTS_ACTIFS = [
    {"service": "reseau", "gravite": "haute", "description": "Coupure intermittente sur le cœur de réseau", "portee": "batiment A"},
    {"service": "impression", "gravite": "moyenne", "description": "Problème de spooler", "portee": "site principal"},
]


def _envelopper_appel(nom: str, entree: dict, sortie: dict) -> ResultatOutil:
    debut = perf_counter()
    latence_ms = mesurer_latence_ms(debut)
    return ResultatOutil(nom=nom, entree=entree, sortie=sortie, statut="ok", latence_ms=latence_ms)


def rechercher_utilisateur(requete: dict) -> ResultatOutil:
    cle = (requete.get("nom") or "").lower()
    resultat = UTILISATEURS.get(cle, {"trouve": False, "message": "Utilisateur introuvable"})
    return _envelopper_appel("rechercher_utilisateur", requete, resultat)


def consulter_equipement(requete: dict) -> ResultatOutil:
    cle = (requete.get("identifiant") or "").lower()
    resultat = EQUIPEMENTS.get(cle, {"trouve": False, "message": "Équipement introuvable"})
    return _envelopper_appel("consulter_equipement", requete, resultat)


def verifier_etat_service(requete: dict) -> ResultatOutil:
    cle = (requete.get("service") or "").lower()
    resultat = SERVICES.get(cle, {"trouve": False, "message": "Service inconnu"})
    return _envelopper_appel("verifier_etat_service", requete, resultat)


def rechercher_incidents_actifs(requete: dict) -> ResultatOutil:
    cle = (requete.get("service") or "").lower()
    incidents = [incident for incident in INCIDENTS_ACTIFS if incident["service"] == cle]
    resultat = {"trouve": bool(incidents), "incidents": incidents}
    return _envelopper_appel("rechercher_incidents_actifs", requete, resultat)


def creer_ticket(requete: dict) -> ResultatOutil:
    resultat = {"ticket_id": "TCK-2026-0001", "message": "Ticket créé dans la file de support"}
    return _envelopper_appel("creer_ticket", requete, resultat)


def mettre_a_jour_ticket(requete: dict) -> ResultatOutil:
    resultat = {"ticket_id": requete.get("ticket_id", ""), "message": "Ticket mis à jour"}
    return _envelopper_appel("mettre_a_jour_ticket", requete, resultat)


def affecter_ticket(requete: dict) -> ResultatOutil:
    resultat = {
        "ticket_id": requete.get("ticket_id", ""),
        "equipe": requete.get("equipe", "support niveau 1"),
        "message": "Ticket affecté",
    }
    return _envelopper_appel("affecter_ticket", requete, resultat)


def escalader_vers_technicien(requete: dict) -> ResultatOutil:
    resultat = {"ticket_id": requete.get("ticket_id", ""), "message": "Escalade enregistrée", "validation_humaine": True}
    return _envelopper_appel("escalader_vers_technicien", requete, resultat)
