import json
from pathlib import Path

import streamlit as st

from src.assistant import traiter_ticket, charger_scenarios_demo
from src.observabilite import charger_journal


BASE_DIR = Path(__file__).resolve().parent
CHEMIN_JOURNAL = BASE_DIR / "logs" / "observabilite.jsonl"


def configurer_page() -> None:
    st.set_page_config(
        page_title="mAIntenance & Assistance",
        page_icon="🛠️",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.markdown(
        """
        <style>
            .stApp {
                background: linear-gradient(180deg, #f4faf4 0%, #ffffff 30%, #eef7ef 100%);
            }
            .bloc-principal {
                padding: 1.2rem 1.4rem;
                border-radius: 18px;
                border: 1px solid rgba(20, 80, 40, 0.12);
                background: rgba(255, 255, 255, 0.78);
                box-shadow: 0 10px 30px rgba(20, 80, 40, 0.08);
            }
            .titre-app {
                font-size: 2.1rem;
                font-weight: 800;
                color: #165c34;
                margin-bottom: 0.25rem;
            }
            .sous-titre {
                color: #40624d;
                margin-bottom: 0.6rem;
            }
            .badges {
                display: flex;
                gap: 0.5rem;
                flex-wrap: wrap;
                margin-top: 0.6rem;
            }
            .badge {
                padding: 0.35rem 0.7rem;
                border-radius: 999px;
                background: #e7f5ea;
                color: #195534;
                border: 1px solid #b9ddc0;
                font-size: 0.84rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def charger_texte_preset(selection: str, scenarios: list[dict]) -> str:
    for scenario in scenarios:
        if scenario["nom"] == selection:
            return scenario["texte"]
    return ""


def afficher_resultat(resultat: dict) -> None:
    st.subheader("Décision structurée")
    colonnes = st.columns(4)
    colonnes[0].metric("Catégorie", resultat["categorie"])
    colonnes[1].metric("Priorité", resultat["priorite"])
    colonnes[2].metric("Équipe", resultat["equipe"])
    colonnes[3].metric("Confiance", f"{resultat['confiance']:.2f}")

    st.markdown("### Synthèse")
    st.write(resultat["resume"])

    st.markdown("### Diagnostic")
    st.write(resultat["diagnostic"])

    if resultat["informations_manquantes"]:
        st.markdown("### Informations manquantes")
        st.write(resultat["informations_manquantes"])
        st.markdown("### Questions ciblées")
        st.write(resultat["questions_ciblees"])

    st.markdown("### Étapes proposées")
    for etape in resultat["etapes_resolution"]:
        st.write(f"- {etape}")

    st.markdown("### Sources consultées")
    if resultat["sources"]:
        for source in resultat["sources"]:
            st.write(f"- {source['id']} — {source['titre']} ({source['score']:.2f})")
            st.caption(source["extrait"])
    else:
        st.write("Aucune source satisfaisante trouvée.")

    st.markdown("### Outils utilisés")
    if resultat["outils_utilises"]:
        for outil in resultat["outils_utilises"]:
            st.write(
                f"- {outil['nom']} | statut: {outil['statut']} | latence: {outil['latence_ms']} ms"
            )
    else:
        st.write("Aucun outil appelé.")

    st.markdown("### Sortie JSON")
    st.json(
        {
            cle: valeur
            for cle, valeur in resultat.items()
            if cle not in {"journal", "trace_complete"}
        }
    )


def afficher_trace(journal: list[dict]) -> None:
    st.subheader("Observabilité")
    if not journal:
        st.info("Aucune trace enregistrée pour le moment.")
        return

    for entree in reversed(journal[-20:]):
        with st.expander(f"{entree['horodatage']} — {entree['composant']}", expanded=False):
            st.write({
                "entree": entree.get("entree"),
                "sortie": entree.get("sortie"),
                "latence_ms": entree.get("latence_ms"),
                "statut": entree.get("statut"),
            })


def afficher_evaluation() -> None:
    st.subheader("Évaluation rapide")
    scenarios = charger_scenarios_demo()
    scores = []
    for scenario in scenarios:
        resultat = traiter_ticket(scenario["texte"], validation_humaine=True)
        correspondance = int(
            resultat["categorie"] == scenario["attendu"]["categorie"]
            and resultat["decision_finale"] == scenario["attendu"]["decision"]
        )
        scores.append(correspondance)
        st.write(
            f"- {scenario['nom']}: catégorie={resultat['categorie']} / décision={resultat['decision_finale']}"
        )

    score_global = sum(scores) / max(len(scores), 1)
    st.success(f"Score fonctionnel simple: {score_global:.0%}")


def main() -> None:
    configurer_page()
    scenarios = charger_scenarios_demo()

    st.markdown(
        """
        <div class="bloc-principal">
            <div class="titre-app">mAIntenance & Assistance</div>
            <div class="sous-titre">Prototype d'assistant intelligent pour comprendre, diagnostiquer, assister et résoudre des tickets IT.</div>
            <div class="badges">
                <span class="badge">Classification</span>
                <span class="badge">RAG local</span>
                <span class="badge">Outils simulés</span>
                <span class="badge">Observabilité</span>
                <span class="badge">Garde-fous</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.header("Paramètres de démo")
        scenario = st.selectbox("Scénario prérempli", [s["nom"] for s in scenarios])
        texte_ticket = st.text_area(
            "Description du ticket",
            value=charger_texte_preset(scenario, scenarios),
            height=220,
        )
        validation_humaine = st.checkbox("Validation humaine déjà obtenue pour les actions sensibles", value=False)
        lancer_analyse = st.button("Analyser le ticket", use_container_width=True)
        st.caption(f"Journal: {CHEMIN_JOURNAL}")

    if "dernier_resultat" not in st.session_state:
        st.session_state["dernier_resultat"] = None

    if lancer_analyse:
        if not texte_ticket.strip():
            st.warning("Merci de saisir une description de ticket.")
        else:
            st.session_state["dernier_resultat"] = traiter_ticket(
                texte_ticket,
                validation_humaine=validation_humaine,
            )

    onglet_resultat, onglet_trace, onglet_eval = st.tabs(["Résultat", "Trace", "Évaluation"])

    with onglet_resultat:
        if st.session_state["dernier_resultat"]:
            afficher_resultat(st.session_state["dernier_resultat"])
        else:
            st.info("Choisissez un scénario puis lancez l'analyse.")

    with onglet_trace:
        journal = charger_journal(CHEMIN_JOURNAL)
        afficher_trace(journal)

    with onglet_eval:
        afficher_evaluation()


if __name__ == "__main__":
    main()
