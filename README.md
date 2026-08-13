# mAIntenance & Assistance

Prototype d'assistant intelligent de support informatique pour le hackathon AI Engineering & Machine Learning de l'ISPM.

## Ce que fait le prototype

- classe un ticket par catégorie, priorité et équipe cible;
- extrait les informations utiles et identifie les manques;
- interroge une base documentaire locale de type RAG;
- appelle des outils simulés avec traces détaillées;
- produit une sortie structurée, exploitable et lisible;
- journalise les étapes pour l'observabilité;
- bloque les actions sensibles sans validation humaine.

## Structure

- `app.py` : interface Streamlit;
- `src/assistant.py` : orchestration du flux;
- `src/classification.py` : catégorisation et extraction;
- `src/recherche_documentaire.py` : recherche documentaire locale;
- `src/outils_simules.py` : outils fictifs du service informatique;
- `src/securite.py` : détection de risques et d'injection;
- `src/observabilite.py` : journal JSONL;
- `data/knowledge_base/` : procédures de dépannage;
- `data/tickets_de_test.json` : scénarios de démonstration;
- `data/inventaire.json` : inventaire fictif;
- `lancer_app.bat` : lancement sous Windows.

## Lancer l'application

1. Installer Python 3.11+.
2. Installer les dépendances : `python -m pip install -r requirements.txt`.
3. Démarrer l'interface : `lancer_app.bat` ou `python -m streamlit run app.py`.

## Évaluation

Le bouton d'évaluation rapide dans l'interface exécute les 4 scénarios obligatoires du sujet et écrit un résumé dans `data/resultats_evaluation.json`.

## Garde-fous

- validation humaine sur les actions sensibles;
- refus des consignes de contournement;
- escalade directe pour les cas cybersécurité;
- sortie structurée avec sources et outils utilisés.

## Limites connues

- la classification repose sur des règles lexicales simples;
- la recherche documentaire est locale et superficielle;
- les outils sont simulés et ne pilotent aucun SI réel;
- les citations proviennent des documents du dossier `data/knowledge_base/`.
