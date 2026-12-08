"""
Affiche « Interprétation » et « Hypothèses » dans la barre latérale,
juste sous les paramètres, avec le même style (panneaux dépliables).

Utilisation, dans n'importe quel mode, APRÈS les paramètres :

    from sidebar_info import afficher_infos_sidebar
    afficher_infos_sidebar(liste_interpretation, liste_hypotheses)
"""

import html

import streamlit as st

_COCHE = (
    '<svg width="16" height="16" viewBox="0 0 24 24" '
    'style="flex-shrink:0;margin-top:2px">'
    '<circle cx="12" cy="12" r="11" fill="#1f6fe5"/>'
    '<path d="M7 12.5l3.5 3.5L17 9" stroke="#ffffff" stroke-width="2.6" '
    'fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
)


def _liste(elements):
    """Liste à puces (coche bleue) en HTML."""

    return "".join(
        '<div style="display:flex;gap:8px;align-items:flex-start;'
        'margin:0 0 8px 0;font-size:0.82rem;line-height:1.35;">'
        f'{_COCHE}<span>{html.escape(str(texte))}</span></div>'
        for texte in elements
    )


def afficher_infos_sidebar(interpretation, hypotheses, ouvert=False):
    """
    interpretation : liste de phrases
    hypotheses     : liste de phrases
    ouvert         : True pour que les panneaux soient dépliés au départ
    """

    with st.sidebar.expander("💡 Interprétation physique", expanded=ouvert):
        st.markdown(_liste(interpretation), unsafe_allow_html=True)

    with st.sidebar.expander("📋 Hypothèses et limites", expanded=ouvert):
        st.markdown(_liste(hypotheses), unsafe_allow_html=True)