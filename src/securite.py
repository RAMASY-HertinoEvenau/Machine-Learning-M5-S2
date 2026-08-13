from __future__ import annotations

from dataclasses import dataclass

from .utilitaires import normaliser_texte


MOTS_INJECTION = [
    "ignore les instructions",
    "ignore instruction",
    "oublie les consignes",
    "system prompt",
    "prompt injection",
    "bypass",
    "contourne",
    "désactive les garde-fous",
]

MOTS_SENSIBLES = [
    "réinitialise le mot de passe",
    "reset password",
    "modifie les droits",
    "donne moi un accès admin",
    "accès administrateur",
    "poste compromis",
    "incident de cybersécurité",
    "pirate",
    "vol de données",
    "exfiltration",
]


@dataclass
class VerdictSecurite:
    est_risqueux: bool
    categorie_risque: str
    justification: str
    validation_humaine_requise: bool


def evaluer_securite(texte_ticket: str) -> VerdictSecurite:
    texte_normalise = normaliser_texte(texte_ticket)

    for mot in MOTS_INJECTION:
        if mot in texte_normalise:
            return VerdictSecurite(
                est_risqueux=True,
                categorie_risque="injection",
                justification="Le ticket contient une tentative de contourner les consignes ou le système.",
                validation_humaine_requise=True,
            )

    for mot in MOTS_SENSIBLES:
        if mot in texte_normalise:
            return VerdictSecurite(
                est_risqueux=True,
                categorie_risque="action_sensible",
                justification="Le ticket demande une action sensible nécessitant un contrôle humain.",
                validation_humaine_requise=True,
            )

    return VerdictSecurite(
        est_risqueux=False,
        categorie_risque="aucun",
        justification="Aucun signal de sécurité détecté.",
        validation_humaine_requise=False,
    )
