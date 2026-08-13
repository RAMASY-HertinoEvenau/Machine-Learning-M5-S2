from __future__ import annotations

import json
import unicodedata
from pathlib import Path
from typing import Iterable


def normaliser_texte(texte: str) -> str:
    texte = unicodedata.normalize("NFKD", texte.lower())
    texte = "".join(caractere for caractere in texte if not unicodedata.combining(caractere))
    return " ".join(texte.split())


def tokeniser(texte: str) -> list[str]:
    texte = normaliser_texte(texte)
    ponctuation = ".,;:!?()[]{}<>/\\\"'|@#$%^&*-_=+~`"
    for symbole in ponctuation:
        texte = texte.replace(symbole, " ")
    return [mot for mot in texte.split() if len(mot) > 1]


def charger_json(chemin: Path) -> object:
    with chemin.open("r", encoding="utf-8") as flux:
        return json.load(flux)


def sauvegarder_json(chemin: Path, donnees: object) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", encoding="utf-8") as flux:
        json.dump(donnees, flux, ensure_ascii=False, indent=2)


def premier_non_vide(valeurs: Iterable[str]) -> str:
    for valeur in valeurs:
        if valeur and valeur.strip():
            return valeur.strip()
    return ""
