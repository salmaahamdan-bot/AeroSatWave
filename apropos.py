import streamlit as st

from plasma import (
    style_page_claire, panneau, puces,
    ic_logo, ic_list, ic_info, ic_flask, ic_plane, ic_bars, ic_pulse
)


# =====================================================
# CONTENU (à modifier ici)
# =====================================================

PROJET = "AeroSatWave – Mini-projet de simulation GSR1"

INTITULE = (
    "Simulation interactive de la propagation des ondes électromagnétiques "
    "entre un avion et un satellite : influence de la fréquence, du plasma "
    "ionosphérique et des pertes de propagation."
)

OBJECTIFS_PLASMA = [
    "Fréquence plasma.",
    "Permittivité relative.",
    "Propagation et coupure.",
    "Évolution du champ électrique.",
]

OBJECTIFS_SATELLITE = [
    "Pertes en espace libre.",
    "Pertes atmosphériques.",
    "Influence de la fréquence.",
    "Retard de propagation.",
]

OBJECTIFS_COMPARAISON = [
    "Configuration LEO.",
    "Configuration GEO.",
    "Comparaison des pertes.",
    "Comparaison des retards.",
]

MODELE_PLASMA = [
    "Fréquence plasma.",
    "Permittivité relative.",
    "Nombre d'onde.",
    "Atténuation du champ électrique.",
]

MODELE_SATELLITE = [
    "Pertes en espace libre (FSPL).",
    "Pertes atmosphériques additionnelles.",
    "Retard de propagation.",
]

MODELE_COMPARAISON = [
    "Configuration LEO / Ku.",
    "Configuration GEO / Ka.",
]

OUTILS = ["Python.", "Streamlit.", "NumPy.", "Plotly."]

PIED = "AeroSatWave | 2026"


# =====================================================
# PAGE
# =====================================================

def afficher_apropos():

    style_page_claire()

    # petit complément : espacement entre les blocs
    st.markdown(
        "<style>.pn{margin-bottom:14px;} .pn-b{padding:12px 16px !important;}"
        ".pn-b.bas{min-height:190px;}"
        ".ap-titre{font-family:'Poppins','Segoe UI',sans-serif;font-size:1.25rem;"
        "font-weight:700;color:#0b2a5b;margin:18px 0 10px 2px;}</style>",
        unsafe_allow_html=True
    )

    # ---------- Barre du haut ----------

    st.markdown(
        '<div class="top-bar">'
        '<div class="top-left">'
        + ic_logo(56)
        + '<div class="top-sep"></div>'
        '<div class="top-titre">AeroSatWave</div>'
        '</div>'
        '<div class="top-pill">' + ic_list("#ffffff", 22)
        + '<span>À propos</span></div>'
        '</div>',
        unsafe_allow_html=True
    )

    # ---------- Intitulé ----------

    corps = (
        '<div class="info-box" style="margin-bottom:0;">'
        + ic_info("#1f6fe5", 28)
        + f'<span><b>{PROJET}</b><br>{INTITULE}</span></div>'
    )
    st.markdown(
        panneau(ic_info("#ffffff", 26), "Intitulé du projet", corps),
        unsafe_allow_html=True
    )

    # ---------- Objectifs ----------

    st.markdown('<div class="ap-titre">Objectifs du projet</div>',
                unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3, gap="medium")

    with c1:
        st.markdown(
            panneau(ic_flask("#ffffff", 26), "Mode Plasma",
                    puces(OBJECTIFS_PLASMA), "bas"),
            unsafe_allow_html=True
        )
    with c2:
        st.markdown(
            panneau(ic_plane("#ffffff", 26), "Mode Satellite",
                    puces(OBJECTIFS_SATELLITE), "bas"),
            unsafe_allow_html=True
        )
    with c3:
        st.markdown(
            panneau(ic_bars("#ffffff", 26), "Comparaison",
                    puces(OBJECTIFS_COMPARAISON), "bas"),
            unsafe_allow_html=True
        )

    # ---------- Modèles physiques ----------

    st.markdown('<div class="ap-titre">Modèles physiques utilisés</div>',
                unsafe_allow_html=True)

    m1, m2, m3 = st.columns(3, gap="medium")

    with m1:
        st.markdown(
            panneau(ic_pulse("#ffffff", 26), "1. Modèle du plasma",
                    puces(MODELE_PLASMA), "bas"),
            unsafe_allow_html=True
        )
    with m2:
        st.markdown(
            panneau(ic_pulse("#ffffff", 26), "2. Modèle satellite",
                    puces(MODELE_SATELLITE), "bas"),
            unsafe_allow_html=True
        )
    with m3:
        st.markdown(
            panneau(ic_pulse("#ffffff", 26), "3. Comparaison LEO / GEO",
                    puces(MODELE_COMPARAISON), "bas"),
            unsafe_allow_html=True
        )

    # ---------- Outils informatiques ----------

    st.markdown('<div class="ap-titre"></div>', unsafe_allow_html=True)

    st.markdown(
        panneau(ic_list("#ffffff", 26), "Outils informatiques",
                puces(OUTILS), "bas"),
        unsafe_allow_html=True
    )

    st.caption(PIED)