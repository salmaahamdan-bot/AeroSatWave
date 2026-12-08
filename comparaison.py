import numpy as np
import plotly.graph_objects as go
import streamlit as st

from plasma import (
    BLEU, VERT, ORANGE, style_page_claire, style_figure, CONFIG_PLOT,
    panneau, carte_resultat, puces, _svg,
    ic_logo, ic_bars, ic_trend, ic_info, ic_bolt, ic_bulb, ic_list
)
from sidebar_info import afficher_infos_sidebar

try:
    from calculs_satellite import calcul_retard
except ImportError:
    from calculs_satellite import calcul_retard

R_TERRE = 6371.0  # rayon moyen de la Terre (km)

# Graphiques sans barre d'outils Plotly (elle recouvre les titres)
CONFIG_COMP = {**CONFIG_PLOT, "displayModeBar": False}

# Légende horizontale placée sous le titre, au-dessus du graphique
LEGENDE_HAUT = dict(orientation="h", yanchor="bottom", y=1.0,
                    xanchor="left", x=0.0, traceorder="normal")

# Valeurs de départ des deux configurations
VALEURS_DEFAUT = {
    "h_leo": 550,
    "f_leo": 12.0,
    "h_geo": 35786,
    "f_geo": 20.0,
}


# =====================================================
# 1. CALCULS (inchangés)
# =====================================================

def distance_oblique(altitude_km, elevation_deg):
    """Distance station -> satellite (km) selon l'angle d'élévation."""
    e = np.radians(elevation_deg)
    return np.sqrt((R_TERRE + altitude_km) ** 2 - (R_TERRE * np.cos(e)) ** 2) \
        - R_TERRE * np.sin(e)


def fspl_db(d_km, f_ghz):
    """Pertes en espace libre (utilisable avec des tableaux)."""
    return 92.45 + 20 * np.log10(d_km) + 20 * np.log10(f_ghz)


def pertes_atmospheriques_db(f_ghz, elevation_deg):
    """Modèle simplifié : gaz + nuages, ramené à l'élévation."""
    a_zenith = 0.04 + 0.006 * f_ghz ** 1.5
    return a_zenith / np.sin(np.radians(max(elevation_deg, 1.0)))


def retard_ms(d_km):
    return calcul_retard(d_km)


def calcul_config(altitude_km, f_ghz, elevation):
    d = distance_oblique(altitude_km, elevation)
    fs = fspl_db(d, f_ghz)
    atm = pertes_atmospheriques_db(f_ghz, elevation)
    return {
        "d": d,
        "fs": fs,
        "atm": atm,
        "tot": fs + atm,
        "t": retard_ms(d),
    }


# =====================================================
# 2. ICÔNES SPÉCIFIQUES À LA COMPARAISON
#    (même style que celles de plasma.py)
# =====================================================

def ic_pin(c="#0b4fd1", t=38):
    return (
        f'<svg width="{t}" height="{t}" viewBox="0 0 24 24" '
        f'xmlns="http://www.w3.org/2000/svg">'
        f'<path d="M12 22s7-6.5 7-12a7 7 0 0 0-14 0c0 5.5 7 12 7 12z" fill="{c}"/>'
        f'<circle cx="12" cy="10" r="2.6" fill="#fff"/></svg>'
    )


def ic_db(c="#16a34a", t=38):
    return (
        f'<svg width="{t}" height="{t}" viewBox="0 0 24 24" '
        f'xmlns="http://www.w3.org/2000/svg" fill="{c}">'
        f'<ellipse cx="12" cy="5.5" rx="8" ry="3"/>'
        f'<path d="M4 8.5c0 1.7 3.6 3 8 3s8-1.3 8-3v3c0 1.7-3.6 3-8 3s-8-1.3-8-3z"/>'
        f'<path d="M4 14.5c0 1.7 3.6 3 8 3s8-1.3 8-3v3c0 1.7-3.6 3-8 3s-8-1.3-8-3z"/>'
        f'</svg>'
    )


def ic_clock(c="#6d28d9", t=36):
    return _svg('<circle cx="12" cy="13.5" r="8"/><path d="M12 9v5l3 2"/>'
                '<path d="M9.5 2.5h5"/>', c, t)


def ic_satellite(c="#ffffff", t=28):
    return _svg(
        '<g transform="rotate(-45 12 12)">'
        '<rect x="9" y="7" width="6" height="10" rx="1.5"/>'
        '<rect x="0.8" y="9" width="6" height="6" rx="1"/>'
        '<rect x="17.2" y="9" width="6" height="6" rx="1"/>'
        '<path d="M6.8 12H9M15 12h2.2"/></g>', c, t)


def ic_dish(c="#ffffff", t=28):
    return _svg('<path d="M4 4a14 14 0 0 0 16 16z"/>'
                '<path d="M12.5 11.5l5-5"/><circle cx="19" cy="5" r="1.4"/>'
                '<path d="M8 21h8"/>', c, t)


# =====================================================
# 3. PAGE
# =====================================================

def _corps_config(cfg):
    """Quatre cartes de résultats pour une configuration."""
    distance = f"{cfg['d']:,.0f} km".replace(",", " ")
    return (
        '<div class="rc-grid">'
        + carte_resultat(ic_pin("#0b4fd1", 38), "Distance", distance, "bleu")
        + carte_resultat(ic_db("#16a34a", 38), "Pertes totales",
                         f"{cfg['tot']:.2f} dB", "vert")
        + carte_resultat(ic_bolt("#f59e0b", 36), "Espace libre",
                         f"{cfg['fs']:.2f} dB", "orange")
        + carte_resultat(ic_clock("#6d28d9", 36), "Retard",
                         f"{cfg['t']:.2f} ms", "violet")
        + '</div>'
    )


def afficher_comparaison():

    style_page_claire()

    # petit complément : les valeurs ne passent pas à la ligne
    st.markdown(
        "<style>"
        ".rc-grid{grid-template-columns:repeat(2,minmax(0,1fr)) !important;gap:10px !important;}"
        ".rc{min-width:0;padding:10px 12px !important;gap:10px !important;}"
        ".rc .ic{width:36px !important;}"
        ".rc .ic svg{width:32px;height:32px;}"
        ".rc > div:last-child{min-width:0;}"
        ".rc .lb{font-size:clamp(.78rem,1vw,.92rem);}"
        ".rc .vl{white-space:nowrap;font-size:clamp(1rem,1.45vw,1.45rem) !important;}"
        ".pn-b{padding:12px !important;}"
        "</style>",
        unsafe_allow_html=True
    )

    # -------------------------------------------------
    # BARRE DU HAUT
    # -------------------------------------------------

    st.markdown(
        '<div class="top-bar">'
        '<div class="top-left">'
        + ic_logo(56)
        + '<div class="top-sep"></div>'
        '<div class="top-titre">AeroSatWave</div>'
        '</div>'
        '<div class="top-pill">' + ic_bars("#ffffff", 22)
        + '<span>Comparaison LEO / GEO</span></div>'
        '</div>',
        unsafe_allow_html=True
    )

    # -------------------------------------------------
    # PARAMÈTRES (sidebar) : on choisit d'abord la configuration,
    # puis on modifie ses curseurs. L'autre configuration garde
    # ses dernières valeurs.
    # -------------------------------------------------

    if "cmp_valeurs" not in st.session_state:
        st.session_state["cmp_valeurs"] = dict(VALEURS_DEFAUT)

    val = st.session_state["cmp_valeurs"]

    with st.sidebar.expander("⚙️ Paramètres de comparaison", expanded=True):

        choix = st.selectbox(
            "Configuration à modifier",
            ["LEO - Orbite basse", "GEO - Orbite géostationnaire"],
            key="cmp_choix"
        )

        st.divider()

        if choix.startswith("LEO"):

            st.markdown("**Configuration LEO**")

            val["h_leo"] = st.slider(
                "Altitude LEO (km)", 300, 2000, val["h_leo"], 50,
                key="cmp_h_leo"
            )
            val["f_leo"] = st.slider(
                "Fréquence LEO (GHz)", 1.0, 40.0, val["f_leo"], 0.5,
                key="cmp_f_leo"
            )

        else:

            st.markdown("**Configuration GEO**")

            val["h_geo"] = st.slider(
                "Altitude GEO (km)", 20000, 40000, val["h_geo"], 100,
                key="cmp_h_geo"
            )
            val["f_geo"] = st.slider(
                "Fréquence GEO (GHz)", 1.0, 40.0, val["f_geo"], 0.5,
                key="cmp_f_geo"
            )

        st.divider()

        elevation = st.slider(
            "Angle d'élévation (°)", 5, 90, 45, 1, key="cmp_elevation"
        )

    h_leo, f_leo = val["h_leo"], val["f_leo"]
    h_geo, f_geo = val["h_geo"], val["f_geo"]

    leo = calcul_config(h_leo, f_leo, elevation)
    geo = calcul_config(h_geo, f_geo, elevation)

    ecart_pertes = geo["tot"] - leo["tot"]
    rapport_retard = geo["t"] / leo["t"]

    # -------------------------------------------------
    # PANNEAUX LEO / GEO
    # -------------------------------------------------

    col_leo, col_geo = st.columns(2, gap="medium")

    with col_leo:
        st.markdown(
            panneau(ic_satellite("#ffffff", 28), "LEO / Ku",
                    _corps_config(leo)),
            unsafe_allow_html=True
        )

    with col_geo:
        st.markdown(
            panneau(ic_dish("#ffffff", 28), "GEO / Ka",
                    _corps_config(geo)),
            unsafe_allow_html=True
        )

    # -------------------------------------------------
    # MESSAGE DE SYNTHÈSE
    # -------------------------------------------------

    st.markdown(
        '<div class="info-box" style="margin-top:12px;">'
        + ic_info("#1f6fe5", 28)
        + f'<span>La configuration GEO présente <b>{ecart_pertes:.2f} dB</b> '
          f'de pertes supplémentaires et un retard <b>{rapport_retard:.1f} '
          f'fois</b> plus grand que la configuration LEO.</span></div>',
        unsafe_allow_html=True
    )

    # -------------------------------------------------
    # PANNEAU DES GRAPHIQUES
    # -------------------------------------------------

    st.markdown(
        '<div class="pn" style="margin-top:6px;margin-bottom:-6px;'
        'border-bottom:none;border-radius:14px 14px 0 0;">'
        '<div class="pn-h">' + ic_trend("#ffffff", 26)
        + '<span>Visualisations graphiques</span></div></div>',
        unsafe_allow_html=True
    )

    g1, g2 = st.columns(2, gap="medium")

    with g1:

        fig1 = go.Figure()
        fig1.add_trace(go.Bar(
            name="Espace libre",
            x=["LEO / Ku", "GEO / Ka"],
            y=[leo["fs"], geo["fs"]],
            marker_color=BLEU
        ))
        fig1.add_trace(go.Bar(
            name="Atmosphère",
            showlegend=False,
            x=["LEO / Ku", "GEO / Ka"],
            y=[leo["atm"], geo["atm"]],
            marker_color=ORANGE
        ))
        fig1.update_layout(barmode="stack")

        style_figure(fig1, "Comparaison des pertes", "Configuration",
                     "Pertes (dB)", marge_haut=95)
        fig1.update_layout(showlegend=True, legend=LEGENDE_HAUT)
        st.plotly_chart(fig1, width="stretch", config=CONFIG_COMP)

    with g2:

        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            name="LEO / Ku",
            x=["LEO / Ku"],
            y=[leo["t"]],
            marker_color=VERT,
            text=[f"{leo['t']:.2f} ms"],
            textposition="outside"
        ))
        fig2.add_trace(go.Bar(
            name="GEO / Ka",
            x=["GEO / Ka"],
            y=[geo["t"]],
            marker_color=ORANGE,
            text=[f"{geo['t']:.2f} ms"],
            textposition="outside"
        ))
        fig2.update_layout(barmode="overlay")

        style_figure(fig2, "Comparaison des retards", "Configuration",
                     "Retard aller simple (ms)", marge_haut=95)
        fig2.update_layout(showlegend=True, legend=LEGENDE_HAUT)
        fig2.update_yaxes(range=[0, geo["t"] * 1.2])
        st.plotly_chart(fig2, width="stretch", config=CONFIG_COMP)

    # ---------- Pertes en fonction de la fréquence ----------

    freqs = np.linspace(1, 40, 400)

    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(
        x=freqs, y=fspl_db(leo["d"], freqs), mode="lines", name="LEO",
        line=dict(color=VERT, width=3),
        hovertemplate="%{y:.2f} dB<extra></extra>"
    ))
    fig3.add_trace(go.Scatter(
        x=freqs, y=fspl_db(geo["d"], freqs), mode="lines", name="GEO",
        line=dict(color=ORANGE, width=3),
        hovertemplate="%{y:.2f} dB<extra></extra>"
    ))
    fig3.add_vline(x=f_leo, line_color=VERT, line_dash="dot",
                   annotation_text=f"LEO {f_leo:.1f} GHz",
                   annotation_position="top left")
    fig3.add_vline(x=f_geo, line_color=ORANGE, line_dash="dot",
                   annotation_text=f"GEO {f_geo:.1f} GHz",
                   annotation_position="top right")

    style_figure(fig3, "Pertes en espace libre en fonction de la fréquence",
                 "Fréquence (GHz)", "Pertes (dB)", hauteur=420,
                 marge_haut=95)
    fig3.update_layout(showlegend=True, legend=LEGENDE_HAUT)
    st.plotly_chart(fig3, width="stretch", config=CONFIG_COMP)

    # -------------------------------------------------
    # INTERPRÉTATION + HYPOTHÈSES (dans la sidebar, sous les paramètres)
    # -------------------------------------------------

    interpretation = [
        f"LEO : altitude {h_leo} km, {f_leo:.1f} GHz, pertes totales "
        f"{leo['tot']:.2f} dB, retard {leo['t']:.2f} ms.",
        f"GEO : altitude {h_geo} km, {f_geo:.1f} GHz, pertes totales "
        f"{geo['tot']:.2f} dB, retard {geo['t']:.2f} ms.",
        f"Écart de pertes (GEO − LEO) : {ecart_pertes:.2f} dB ; rapport des "
        f"retards (GEO / LEO) : {rapport_retard:.1f}.",
        "L'orbite GEO impose une distance bien plus grande, donc des pertes "
        "et un retard plus élevés. L'orbite LEO offre un meilleur bilan de "
        "liaison mais demande plusieurs satellites pour assurer la couverture.",
    ]

    hypotheses = [
        "Mêmes formules que le Mode 2 (FSPL, pertes atmosphériques "
        "simplifiées, retard d/c).",
        "Même angle d'élévation pour les deux configurations.",
        "Pluie, dépointage, gains d'antenne et effet Doppler non pris "
        "en compte.",
    ]

    afficher_infos_sidebar(interpretation, hypotheses)