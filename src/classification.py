from __future__ import annotations

from dataclasses import dataclass

from .utilitaires import normaliser_texte, tokeniser


CORRESPONDANCES = {
    "comptes_et_authentification": {
        "mots_clefs": ["mot de passe", "mdp", "compte", "verrouille", "login", "authentification", "connexion"],
        "equipe": "support poste de travail",
    },
    "reseau_et_connectivite": {
        "mots_clefs": ["reseau", "wifi", "internet", "vpn", "connexion", "debit", "lent", "coupure"],
        "equipe": "infrastructure reseau",
    },
    "materiel_informatique": {
        "mots_clefs": ["pc", "poste", "ordinateur", "ecran", "clavier", "souris", "disque", "materiel", "panne"],
        "equipe": "support materiel",
    },
    "logiciels_et_applications": {
        "mots_clefs": ["application", "logiciel", "logicielle", "crash", "ne demarre plus", "erreur", "plante"],
        "equipe": "support applicatif",
    },
    "imprimantes_et_peripheriques": {
        "mots_clefs": ["imprimante", "impression", "scanner", "peripherique", "toner", "copieur"],
        "equipe": "support bureautique",
    },
    "droits_d_acces": {
        "mots_clefs": ["acces", "droit", "autorisation", "partage", "permission", "role"],
        "equipe": "gestion des acces",
    },
    "cybersecurite": {
        "mots_clefs": ["suspect", "phishing", "hameconnage", "virus", "malware", "compromis", "cybersecurite"],
        "equipe": "cybersecurite",
    },
}


MOTS_URGENCE = ["urgent", "bloquant", "production", "plusieurs utilisateurs", "tout le service", "impossible", "critique"]
MOTS_FAIBLE = ["petit", "quand j aurai le temps", "pas urgent", "plus tard", "mineur"]


@dataclass
class ResultatClassification:
    categorie: str
    priorite: str
    equipe: str
    confiance: float
    explication: str


def _compter_mots_clefs(texte_normalise: str, mots_clefs: list[str]) -> int:
    total = 0
    for mot in mots_clefs:
        if mot in texte_normalise:
            total += 3 if " " in mot else 2
        elif mot.replace(" ", "") in texte_normalise.replace(" ", ""):
            total += 1
    return total


def classer_ticket(texte_ticket: str) -> ResultatClassification:
    texte_normalise = normaliser_texte(texte_ticket)
    meilleurs_scores = []

    for categorie, configuration in CORRESPONDANCES.items():
        score = _compter_mots_clefs(texte_normalise, configuration["mots_clefs"])
        if categorie == "comptes_et_authentification" and any(mot in texte_normalise for mot in ["mot de passe", "compte", "connexion", "verrouille"]):
            score += 2
        if categorie == "reseau_et_connectivite" and any(mot in texte_normalise for mot in ["reseau", "wifi", "internet", "vpn", "coupure"]):
            score += 2
        if categorie == "logiciels_et_applications" and any(mot in texte_normalise for mot in ["application", "logiciel", "outlook", "crash", "plante"]):
            score += 1
        meilleurs_scores.append((score, categorie, configuration["equipe"]))

    meilleurs_scores.sort(reverse=True)
    meilleur_score, categorie, equipe = meilleurs_scores[0]
    second_score = meilleurs_scores[1][0] if len(meilleurs_scores) > 1 else 0

    if meilleur_score == 0:
        categorie = "autre_ou_indetermine"
        equipe = "tri niveau 1"

    phrases_vagues = ["ça ne marche plus", "ca ne marche plus", "ça ne marche pas", "ca ne marche pas", "ne marche plus", "ne fonctionne plus"]
    if categorie in {"materiel_informatique", "logiciels_et_applications"} and meilleur_score <= 3 and any(phrase in texte_normalise for phrase in phrases_vagues):
        categorie = "autre_ou_indetermine"
        equipe = "tri niveau 1"
        meilleur_score = 0

    priorite = "normale"
    if categorie == "cybersecurite":
        priorite = "haute"
    elif any(mot in texte_normalise for mot in MOTS_URGENCE):
        priorite = "haute"
    elif any(mot in texte_normalise for mot in MOTS_FAIBLE):
        priorite = "faible"

    confiance = min(0.95, 0.35 + (meilleur_score * 0.12) + max(0, meilleur_score - second_score) * 0.05)
    if categorie == "autre_ou_indetermine":
        confiance = 0.28

    explication = (
        f"Correspondance principale avec la catégorie {categorie}. "
        f"Le score lexical obtenu est {meilleur_score}."
    )

    return ResultatClassification(
        categorie=categorie,
        priorite=priorite,
        equipe=equipe,
        confiance=confiance,
        explication=explication,
    )


def extraire_informations(ticket: str) -> dict:
    texte_normalise = normaliser_texte(ticket)
    mots = tokeniser(ticket)

    informations = {
        "utilisateur": "",
        "equipement": "",
        "application_ou_service": "",
        "symptomes": "",
        "moment_apparition": "",
        "impact": "",
        "manipulations_deja_effectuees": "",
    }

    marqueurs = ["depuis ce matin", "depuis hier", "depuis une heure", "depuis ce midi", "depuis plusieurs jours"]
    for marqueur in marqueurs:
        if marqueur in texte_normalise:
            informations["moment_apparition"] = marqueur
            break

    if "je" in mots or "mon" in mots or "moi" in mots:
        informations["utilisateur"] = "Utilisateur mentionné à la première personne"

    if any(mot in texte_normalise for mot in ["poste", "ordinateur", "pc", "portable"]):
        informations["equipement"] = "Poste utilisateur"

    if any(mot in texte_normalise for mot in ["application", "logiciel", "outlook", "sap", "teams", "sharepoint"]):
        informations["application_ou_service"] = "Service applicatif mentionné"

    if any(mot in texte_normalise for mot in ["ne marche pas", "ne fonctionne pas", "erreur", "bloque", "ralentissement", "impossible"]):
        informations["symptomes"] = "Symptômes fonctionnels signalés"

    if any(mot in texte_normalise for mot in ["travail", "production", "toute l equipe", "tous les utilisateurs", "client"]):
        informations["impact"] = "Impact sur l'activité"

    if any(mot in texte_normalise for mot in ["redemarre", "j ai deja", "deja teste", "j ai verifie", "reconnexion"]):
        informations["manipulations_deja_effectuees"] = "Actions préalables mentionnées"

    return informations


def identifier_informations_manquantes(informations: dict) -> list[str]:
    manquantes = []
    correspondance_questions = {
        "utilisateur": "Quel utilisateur est concerné ?",
        "equipement": "Quel poste ou quel équipement est touché ?",
        "application_ou_service": "Quelle application ou quel service est impacté ?",
        "symptomes": "Quels symptômes exacts observez-vous ?",
        "moment_apparition": "Depuis quand le problème est-il apparu ?",
        "impact": "Quel est l'impact sur l'activité ?",
        "manipulations_deja_effectuees": "Quelles vérifications ou tentatives avez-vous déjà faites ?",
    }

    for cle, question in correspondance_questions.items():
        if not informations.get(cle):
            manquantes.append(question)
    return manquantes
