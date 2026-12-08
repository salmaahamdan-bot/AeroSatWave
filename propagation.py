import math
import random

import numpy as np
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from calculs_satellite import (
    calcul_fspl,
    calcul_pertes_totales,
    calcul_retard,
    calcul_rtt,
)
from sidebar_info import afficher_infos_sidebar
from plasma import (
    BLEU, VERT, ORANGE,
    style_page_claire, panneau, carte_resultat, puces,
    style_figure, CONFIG_PLOT,
    ic_logo, ic_pulse, ic_plane, ic_bars, ic_bulb, ic_list, ic_info,
    ic_trend, ic_bolt
)


# Couleurs des couches : utilisées à la fois par le dessin et par la légende
COL_ION = "#3d3f9a"     # ionosphère
COL_ATM = "#3fa0f0"     # atmosphère
COL_TERRE = "#2f7fd0"   # Terre (haut du dégradé)
COL_TERRE_BAS = "#0d2a55"


# =====================================================
# STYLE SPÉCIFIQUE À LA PAGE (liste déroulante de la sidebar)
# =====================================================

STYLE_SATELLITE = """
<style>
/* Liste déroulante sombre dans la barre latérale */
[data-testid="stSidebar"] [data-baseweb="select"],
[data-testid="stSidebar"] [data-baseweb="select"] > div,
[data-testid="stSidebar"] [data-testid="stSelectbox"] div[role="combobox"],
[data-testid="stSidebar"] [data-testid="stSelectbox"] input {
    background: #0d1b3a !important;
    background-color: #0d1b3a !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border-color: #4aa3ff !important;
    border-radius: 8px !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] svg { fill: #ffffff !important; }

/* Menu qui s'ouvre */
div[data-baseweb="popover"],
div[data-baseweb="popover"] ul,
div[data-baseweb="popover"] li {
    background: #0d1b3a !important;
    color: #ffffff !important;
}
div[data-baseweb="popover"] li:hover { background: #16346b !important; }

/* Curseurs bleus */
[data-testid="stSlider"] [role="slider"] { background-color: #4aa3ff !important; }
[data-testid="stSliderThumbValue"] { color: #4aa3ff !important; }

/* Cartes de résultats compactes (grille 2x2) */
.sat-cards .rc { padding: 6px 14px; gap: 12px; min-height: 58px; }
.sat-cards .rc .ic { width: 38px; }
.sat-cards .rc .ic svg { width: 30px; height: 30px; }
.sat-cards .rc .lb { font-size: 0.82rem; }
.sat-cards .rc .vl { font-size: 1.25rem; line-height: 1.1; }
.sat-cards .rc .lb { white-space: nowrap; }

[data-testid="stSidebar"] [data-baseweb="select"] div {
    background-color: #0d1b3a !important;
}

/* Cadre du schéma */
iframe[title="streamlit.components.v1.html"] {
    border-radius: 0 0 14px 14px;
}
</style>
"""


# =====================================================
# ICÔNES SPÉCIFIQUES
# =====================================================

def icone_antenne(c, taille=38):
    return (
        f'<svg viewBox="0 0 48 48" width="{taille}" height="{taille}" '
        f'fill="none" stroke="{c}" stroke-width="3" '
        f'stroke-linecap="round" stroke-linejoin="round">'
        f'<circle cx="24" cy="15" r="2.5" fill="{c}"/>'
        '<path d="M24 19 L14 43 M24 19 L34 43 M18.5 33 H29.5"/>'
        '<path d="M16 10 a11 11 0 0 0 0 10 M32 10 a11 11 0 0 1 0 10"/>'
        '<path d="M11 6 a19 19 0 0 0 0 18 M37 6 a19 19 0 0 1 0 18"/>'
        '</svg>'
    )


def icone_horloge(c, taille=38):
    return (
        f'<svg viewBox="0 0 48 48" width="{taille}" height="{taille}" '
        f'fill="none" stroke="{c}" stroke-width="3" '
        f'stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="24" cy="24" r="18"/>'
        '<path d="M24 12 V24 L32 28"/>'
        '</svg>'
    )


def icone_aller_retour(c, taille=38):
    return (
        f'<svg viewBox="0 0 48 48" width="{taille}" height="{taille}" '
        f'fill="none" stroke="{c}" stroke-width="3.2" '
        f'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M8 17 H38 M31 10 L38 17 L31 24"/>'
        '<path d="M40 33 H10 M17 26 L10 33 L17 40"/>'
        '</svg>'
    )


# =====================================================
# CALCUL VECTORISÉ DES PERTES (pour les courbes)
# =====================================================

def calcul_pertes(distance_km, frequence_ghz):
    """Même formule que calcul_fspl, mais utilisable avec des tableaux."""

    return (
        92.45
        + 20 * np.log10(distance_km)
        + 20 * np.log10(frequence_ghz)
    )


# =====================================================
# SCHÉMA DYNAMIQUE (SVG, entièrement vectoriel)
# =====================================================

def _chevauche(a, b, marge=6):
    """True si les rectangles a et b (x, y, w, h) se touchent."""

    ax, ay, aw, ah = a
    bx, by, bw, bh = b

    return not (
        ax + aw + marge <= bx or bx + bw + marge <= ax
        or ay + ah + marge <= by or by + bh + marge <= ay
    )


def _placer(candidats, w, h, interdits):
    """Premier emplacement libre (dans le cadre, sans chevauchement)."""

    for x, y in candidats:
        r = (x, y, w, h)
        dans_cadre = 4 <= x and x + w <= 796 and 4 <= y and y + h <= 696
        if dans_cadre and not any(_chevauche(r, z) for z in interdits):
            return r

    x, y = candidats[0]
    return (x, y, w, h)


def schema_html(f, d, a, t):
    """
    f : fréquence (GHz)
    d : distance avion-satellite (km)
    a : pertes atmosphériques (dB)
    t : épaisseur de l'ionosphère (km)
    """

    H = 700  # hauteur du schéma (augmenter pour un schéma plus haut)
    CX, CY, R, ATM = 400, 1260, 700, 14
    ANG_DEG = 28
    ang = math.radians(ANG_DEG)

    # Position de l'avion (juste au-dessus du sol)
    PX = 140
    PY = CY - math.sqrt(R**2 - (PX - CX) ** 2) - 12

    # Ionosphère : l'épaisseur change le rayon du cercle violet
    ion_r = R + ATM + t * 0.12

    # Distance : échelle logarithmique (100 km -> 40 000 km)
    L = 110 + (math.log10(d) - 2) / (math.log10(40000) - 2) * 480
    sx = PX + L * math.cos(ang)
    sy = PY - L * math.sin(ang)

    # Fréquence : longueur d'onde dessinée
    wl = max(8, 300 / f)
    debut = 55  # l'onde part du nez de l'avion
    pts = []
    s = 0
    while s <= L - debut - 30:
        o = 5 * math.sin(2 * math.pi * s / wl)
        u = debut + s
        x = PX + u * math.cos(ang) - math.sin(ang) * o
        y = PY - u * math.sin(ang) - math.cos(ang) * o
        pts.append(f"{x:.1f},{y:.1f}")
        s += 2

    # Pertes atmosphériques : l'onde devient plus pâle
    opacite = max(0.25, 1 - a / 25)

    # Fond : ciel dégradé + étoiles
    alea = random.Random(7)
    etoiles = "".join(
        f'<circle cx="{alea.uniform(0, 800):.0f}" '
        f'cy="{alea.uniform(0, H * 0.7):.0f}" '
        f'r="{alea.choice([0.6, 0.9, 1.2])}" fill="#ffffff" '
        f'fill-opacity="{alea.uniform(0.35, 0.95):.2f}"/>'
        for _ in range(130)
    )
    fond = (
        '<defs><linearGradient id="ciel" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#02050d"/>'
        '<stop offset="1" stop-color="#0a1a3a"/></linearGradient>'
        '<radialGradient id="terre-g" cx="50%" cy="0%" r="75%">'
        f'<stop offset="0" stop-color="{COL_TERRE}"/>'
        f'<stop offset="1" stop-color="{COL_TERRE_BAS}"/></radialGradient></defs>'
        f'<rect x="0" y="0" width="800" height="{H}" fill="url(#ciel)"/>'
        + etoiles
    )

    # Terre, atmosphère, ionosphère
    decor = f"""
      <circle cx="{CX}" cy="{CY}" r="{ion_r}"
              fill="{COL_ION}"/>
      <circle cx="{CX}" cy="{CY}" r="{R + ATM}"
              fill="{COL_ATM}"/>
      <circle cx="{CX}" cy="{CY}" r="{R + ATM}" fill="none"
              stroke="#8fd0ff" stroke-opacity=".8" stroke-width="1.5"/>
      <circle cx="{CX}" cy="{CY}" r="{R}" fill="url(#terre-g)"/>
    """

    # Légende (couches de l'atmosphère)
    legende = (
        '<rect x="644" y="612" width="146" height="76" rx="8" '
        'fill="#071226" fill-opacity=".82" stroke="#4aa3ff" stroke-opacity=".7"/>'
        f'<rect x="656" y="624" width="12" height="12" rx="3" fill="{COL_ION}"/>'
        '<text x="676" y="634" fill="#ffffff" font-size="11">Ionosphère</text>'
        f'<rect x="656" y="646" width="12" height="12" rx="3" fill="{COL_ATM}"/>'
        '<text x="676" y="656" fill="#ffffff" font-size="11">Atmosphère</text>'
        f'<rect x="656" y="668" width="12" height="12" rx="3" fill="{COL_TERRE}"/>'
        '<text x="676" y="678" fill="#ffffff" font-size="11">Terre</text>'
    )

    # Avion de ligne vu de côté, nez vers la droite (le nez est en x = +56)
    avion = (
        f'<g transform="translate({PX},{PY}) rotate({-ANG_DEG}) scale(1.15)" '
        'style="filter:drop-shadow(0 2px 3px rgba(0,0,0,.55))">'
        # empennage horizontal (côté éloigné)
        '<path d="M-46 0 L-60 12 L-49 12 L-33 3Z" fill="#a9bddc"/>'
        # aile éloignée
        '<path d="M0 -3 L-18 -17 L-8 -17 L14 -3Z" fill="#b9cce6"/>'
        # dérive
        '<path d="M-47 -5 L-58 -27 L-45 -27 L-28 -9Z" fill="#1f6fe5"/>'
        # fuselage
        '<path d="M-50 -1 C-50 -8 -32 -11 -4 -11 L30 -11 '
        'C45 -11 55 -5 58 0 C55 5 45 9 30 9 L-30 9 C-42 9 -50 5 -50 -1Z" '
        'fill="#f4f8fd" stroke="#9db3d3" stroke-width="1"/>'
        # bande bleue
        '<path d="M-46 4 L40 4" stroke="#2f9bff" stroke-width="2.2" '
        'stroke-linecap="round"/>'
        # hublots
        '<g fill="#2f9bff">'
        '<circle cx="-34" cy="-3" r="1.7"/><circle cx="-26" cy="-3" r="1.7"/>'
        '<circle cx="-18" cy="-3" r="1.7"/><circle cx="-10" cy="-3" r="1.7"/>'
        '<circle cx="-2" cy="-3" r="1.7"/><circle cx="6" cy="-3" r="1.7"/>'
        '<circle cx="14" cy="-3" r="1.7"/><circle cx="22" cy="-3" r="1.7"/>'
        '</g>'
        # cockpit
        '<path d="M36 -7 C42 -7 48 -5 51 -2 L36 -2Z" fill="#1f4f9e"/>'
        # aile proche
        '<path d="M2 5 L-22 28 L-10 28 L24 5Z" fill="#dfe9f7" '
        'stroke="#9db3d3" stroke-width="1"/>'
        # réacteur
        '<rect x="-2" y="14" width="18" height="8" rx="4" fill="#8aa4c8" '
        'stroke="#6f89b0" stroke-width="1"/>'
        '<rect x="14" y="15.5" width="3" height="5" rx="1.5" fill="#34476b"/>'
        '</g>'
    )

    # Satellite : corps doré, deux panneaux solaires, antenne parabolique
    panneau_sol = (
        '<rect x="0" y="-15" width="42" height="30" fill="#1b4fb8" '
        'stroke="#9fd0ff" stroke-width="1.2"/>'
        '<path d="M10.5 -15 V15 M21 -15 V15 M31.5 -15 V15 M0 0 H42" '
        'stroke="#6fb1ff" stroke-width="0.8" fill="none"/>'
        '<rect x="0" y="-15" width="42" height="9" fill="#ffffff" '
        'fill-opacity=".10"/>'
    )
    sat = (
        f'<g transform="translate({sx},{sy}) rotate({-ANG_DEG - 3}) scale(1.1)" '
        'style="filter:drop-shadow(0 2px 4px rgba(0,0,0,.6))">'
        '<defs><linearGradient id="or-sat" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#f7d58b"/>'
        '<stop offset=".5" stop-color="#f5c26b"/>'
        '<stop offset="1" stop-color="#c98f2e"/></linearGradient></defs>'
        # bras des panneaux
        '<path d="M-13 0 H-20 M13 0 H20" stroke="#cfd8e6" stroke-width="3"/>'
        # panneaux solaires
        f'<g transform="translate(-62 0)">{panneau_sol}</g>'
        f'<g transform="translate(20 0)">{panneau_sol}</g>'
        # corps
        '<rect x="-13" y="-17" width="26" height="34" rx="4" '
        'fill="url(#or-sat)" stroke="#a87420" stroke-width="1"/>'
        '<rect x="-13" y="-5" width="26" height="4" fill="#8a5d14" '
        'fill-opacity=".45"/>'
        '<circle cx="0" cy="8" r="3" fill="#2f9bff"/>'
        # antenne parabolique
        '<path d="M0 -17 V-27" stroke="#cfd8e6" stroke-width="2"/>'
        '<path d="M-11 -33 Q0 -22 11 -33Z" fill="#e8f1ff" '
        'stroke="#9db3d3" stroke-width="1"/>'
        '<circle cx="0" cy="-30" r="1.6" fill="#ff5a4d"/>'
        '</g>'
    )

    # -------------------------------------------------
    # PLACEMENT AUTOMATIQUE DES ÉTIQUETTES (sans chevauchement)
    # -------------------------------------------------

    interdits = []
    interdits.append((12, 12, 236, 26))                  # titre du schéma
    interdits.append((644, 612, 146, 76))                # légende
    interdits.append((PX - 60, PY - 30, 120, 60))        # avion
    interdits.append((sx - 45, sy - 30, 90, 60))         # satellite

    # Étiquette "Avion"
    r_avion = _placer(
        [(PX - 32, PY + 48), (PX - 32, PY - 78), (PX + 60, PY + 30)],
        64, 22, interdits
    )
    interdits.append(r_avion)

    # Étiquette "Satellite" : en dessous, sinon au-dessus, à droite, à gauche
    r_sat = _placer(
        [(sx - 40, sy + 44), (sx - 40, sy - 66),
         (sx + 60, sy - 11), (sx - 140, sy - 11)],
        80, 22, interdits
    )
    interdits.append(r_sat)

    # L'onde ne doit pas être cachée par la boîte d'informations
    for k in range(13):
        zx = PX + (sx - PX) * k / 12
        zy = PY + (sy - PY) * k / 12
        interdits.append((zx - 8, zy - 8, 16, 16))

    # Boîte d'informations : plusieurs positions testées
    mx = (PX + sx) / 2
    my = (PY + sy) / 2
    r_info = _placer(
        [(mx - 112, my - 82), (mx - 62, my + 30), (mx + 10, my - 90),
         (mx - 150, my - 40), (mx + 30, my + 25), (560, 60), (20, 60)],
        124, 54, interdits
    )

    ax, ay = r_avion[0], r_avion[1]
    bx, by = r_sat[0], r_sat[1]
    ix, iy = r_info[0], r_info[1]

    return f"""
    <body style="margin:0;background:transparent">
    <svg viewBox="0 0 800 {H}"
         style="display:block;width:100%;border-radius:0 0 12px 12px;background:#050a16;
                font-family:sans-serif">

      {fond}

      {decor}

      <polyline points="{' '.join(pts)}" fill="none"
                stroke="#ffb347" stroke-width="2" opacity="{opacite}"/>

      {avion}
      <rect x="{ax}" y="{ay}" width="64" height="22" rx="11"
            fill="#0b1630" fill-opacity=".85" stroke="#4aa3ff" stroke-opacity=".7"/>
      <text x="{ax + 32}" y="{ay + 15}" text-anchor="middle"
            fill="#ffffff" font-size="12">Avion</text>

      {sat}
      <rect x="{bx}" y="{by}" width="80" height="22" rx="11"
            fill="#0b1630" fill-opacity=".85" stroke="#4aa3ff" stroke-opacity=".7"/>
      <text x="{bx + 40}" y="{by + 15}" text-anchor="middle"
            fill="#ffffff" font-size="12">Satellite</text>

      <rect x="{ix}" y="{iy}" width="124" height="54" rx="7"
            fill="#071226" fill-opacity=".82" stroke="#4aa3ff"
            stroke-opacity=".7" stroke-width="1"/>
      <text x="{ix + 8}" y="{iy + 14}" fill="#9fb4d9" font-size="10">Distance <tspan fill="#ffffff" font-weight="600">{d} km</tspan></text>
      <text x="{ix + 8}" y="{iy + 25.5}" fill="#9fb4d9" font-size="10">Fréquence <tspan fill="#ffffff" font-weight="600">{f:.2f} GHz</tspan></text>
      <text x="{ix + 8}" y="{iy + 37}" fill="#9fb4d9" font-size="10">Pertes <tspan fill="#ffffff" font-weight="600">{a:.1f} dB</tspan></text>
      <text x="{ix + 8}" y="{iy + 48.5}" fill="#9fb4d9" font-size="10">Ionosphère <tspan fill="#ffffff" font-weight="600">{t} km</tspan></text>

      {legende}

      <rect x="12" y="12" width="236" height="26" rx="13"
            fill="#0b1630" fill-opacity=".85" stroke="#4aa3ff" stroke-opacity=".6"/>
      <text x="26" y="30" fill="#ffffff" font-size="13" font-weight="600">
        Schéma dynamique avion-satellite</text>
    </svg>
    <script>
      // Ajuste la hauteur du cadre à celle du schéma (pas d'espace vide)
      function ajuster() {{
        try {{
          var h = document.querySelector("svg").getBoundingClientRect().height;
          window.frameElement.style.height = Math.ceil(h) + "px";
        }} catch (e) {{}}
      }}
      window.addEventListener("load", ajuster);
      window.addEventListener("resize", ajuster);
    </script>
    </body>
    """


# =====================================================
# PETITS COMPOSANTS HTML
# =====================================================

def entete_panneau(icone, titre):
    """En-tête bleu d'un panneau dont le contenu est un composant Streamlit."""

    st.markdown(
        '<div class="pn" style="margin-top:6px;margin-bottom:-6px;'
        'border-bottom:none;border-radius:14px 14px 0 0;">'
        f'<div class="pn-h">{icone}<span>{titre}</span></div></div>',
        unsafe_allow_html=True
    )


def type_orbite(distance_km):
    if distance_km < 2000:
        return "Orbite basse (LEO)", "vert"
    if distance_km < 20000:
        return "Orbite moyenne (MEO)", "bleu"
    return "Orbite haute (GEO)", "orange"


# =====================================================
# MODE 2 : SIMULATION SATELLITE
# =====================================================

def afficher_satellite():

    style_page_claire()
    st.markdown(STYLE_SATELLITE, unsafe_allow_html=True)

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
        '<div class="top-pill">' + ic_plane("#ffffff", 22)
        + '<span>Mode Satellite</span></div>'
        '</div>',
        unsafe_allow_html=True
    )

    # -------------------------------------------------
    # PARAMÈTRES (sidebar)
    # -------------------------------------------------

    with st.sidebar.expander("⚙️ Paramètres satellitaires", expanded=True):

        configuration = st.selectbox(
            "Configuration satellite",
            ["LEO - Orbite basse", "GEO - Orbite géostationnaire"]
        )

        # Valeurs par défaut selon la configuration
        if configuration == "LEO - Orbite basse":
            distance_defaut = 550
            frequence_defaut = 12.0
        else:
            distance_defaut = 35786
            frequence_defaut = 20.0

        frequence = st.slider(
            "Fréquence de l'onde (GHz)",
            min_value=1.0,
            max_value=40.0,
            value=frequence_defaut,
            step=0.1,
            key=f"freq_{configuration}"
        )

        distance = st.slider(
            "Distance avion-satellite (km)",
            min_value=100,
            max_value=40000,
            value=distance_defaut,
            step=100,
            key=f"dist_{configuration}"
        )

        pertes_atmosphere = st.slider(
            "Pertes atmosphériques additionnelles (dB)",
            min_value=0.0,
            max_value=20.0,
            value=3.0,
            step=0.1
        )

        epaisseur_ionosphere = st.slider(
            "Épaisseur de l'ionosphère (km)",
            min_value=50,
            max_value=1000,
            value=300,
            step=10
        )

    # -------------------------------------------------
    # CALCULS (fonctions de calcul_satellite.py)
    # -------------------------------------------------

    pertes_espace, pertes_totales = calcul_pertes_totales(
        distance,
        frequence,
        pertes_atmosphere
    )

    retard = calcul_retard(distance)
    rtt = calcul_rtt(distance)

    orbite, couleur_orbite = type_orbite(distance)

    # -------------------------------------------------
    # PANNEAUX DU HAUT : SCHÉMA + RÉSULTATS
    # -------------------------------------------------

    col_schema, col_res = st.columns([1.7, 1], gap="medium")

    with col_schema:

        entete_panneau(ic_plane("#ffffff", 26), "Schéma dynamique avion-satellite")

        components.html(
            schema_html(
                frequence,
                distance,
                pertes_atmosphere,
                epaisseur_ionosphere
            ),
            height=560
        )

    with col_res:

        cartes = (
            '<div class="rc-grid sat-cards" style="grid-template-columns:1fr;gap:8px;">'
            + carte_resultat(icone_antenne("#0b4fd1"), "Pertes en espace libre",
                             f"{pertes_espace:.2f} dB", "bleu")
            + carte_resultat(ic_bars("#16a34a", 36), "Pertes totales",
                             f"{pertes_totales:.2f} dB", "vert")
            + carte_resultat(icone_horloge("#e07b00"), "Retard aller",
                             f"{retard:.3f} ms", "orange")
            + carte_resultat(icone_aller_retour("#6d28d9"), "Retard aller-retour",
                             f"{rtt:.3f} ms", "violet")
            + '</div>'
        )

        etat = (
            f'<div class="etat-box {couleur_orbite}" style="margin:10px 0 0 0;padding:8px 14px;">'
            f'<span>{orbite}</span></div>'
        )

        corps = (
            '<div class="pn-titre">' + ic_bars("#0b2a5b", 26)
            + '<span>Résultats numériques</span></div>'
            + cartes + etat
        )

        st.markdown(
            panneau(ic_pulse("#ffffff", 26), "Étude de la liaison", corps),
            unsafe_allow_html=True
        )

    # -------------------------------------------------
    # PANNEAU DES GRAPHIQUES
    # -------------------------------------------------

    entete_panneau(ic_trend("#ffffff", 26), "Étude de propagation – Graphiques")

    col_g1, col_g2 = st.columns(2, gap="medium")

    # ---------- GRAPHIQUE 1 : PERTES SELON LA FRÉQUENCE ----------

    with col_g1:

        frequences = np.linspace(1, 40, 200)

        pertes_frequences = calcul_pertes(distance, frequences) + pertes_atmosphere

        fig1 = go.Figure()

        fig1.add_trace(
            go.Scatter(
                x=frequences,
                y=pertes_frequences,
                mode="lines",
                name="Pertes totales",
                line=dict(color=BLEU, width=3),
                hovertemplate="%{x:.1f} GHz : %{y:.2f} dB<extra></extra>"
            )
        )

        fig1.add_trace(
            go.Scatter(
                x=[frequence, frequence],
                y=[pertes_frequences.min(), pertes_frequences.max()],
                mode="lines",
                name=f"f = {frequence:.2f} GHz",
                line=dict(color="#e53935", width=2, dash="dash"),
                hoverinfo="skip"
            )
        )

        style_figure(
            fig1,
            "Pertes en fonction de la fréquence",
            "Fréquence (GHz)",
            "Pertes (dB)",
            hauteur=380,
            marge_haut=95
        )
        fig1.update_layout(
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.0,
                        xanchor="left", x=0.0)
        )

        st.plotly_chart(fig1, width="stretch", theme=None, config=CONFIG_PLOT)

    # ---------- GRAPHIQUE 2 : PERTES SELON LA DISTANCE ----------

    with col_g2:

        distances = np.linspace(100, 40000, 200)

        pertes_distances = calcul_pertes(distances, frequence) + pertes_atmosphere

        fig2 = go.Figure()

        fig2.add_trace(
            go.Scatter(
                x=distances,
                y=pertes_distances,
                mode="lines",
                name="Pertes totales",
                line=dict(color=VERT, width=3),
                hovertemplate="%{x:,.0f} km : %{y:.2f} dB<extra></extra>"
            )
        )

        fig2.add_trace(
            go.Scatter(
                x=[distance, distance],
                y=[pertes_distances.min(), pertes_distances.max()],
                mode="lines",
                name=f"d = {distance} km",
                line=dict(color="#e53935", width=2, dash="dash"),
                hoverinfo="skip"
            )
        )

        style_figure(
            fig2,
            "Pertes en fonction de la distance",
            "Distance (km)",
            "Pertes (dB)",
            hauteur=380,
            marge_haut=95
        )
        fig2.update_layout(
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=1.0,
                        xanchor="left", x=0.0)
        )

        st.plotly_chart(fig2, width="stretch", theme=None, config=CONFIG_PLOT)

    # -------------------------------------------------
    # PANNEAUX DU BAS : INTERPRÉTATION + HYPOTHÈSES
    # -------------------------------------------------

    interpretation = [
        f"À {frequence:.2f} GHz et pour {distance} km, les pertes en espace "
        f"libre atteignent {pertes_espace:.2f} dB.",
        f"Avec {pertes_atmosphere:.1f} dB de pertes atmosphériques "
        f"additionnelles, les pertes totales sont de {pertes_totales:.2f} dB.",
        f"Le retard de propagation est de {retard:.3f} ms à l'aller, soit "
        f"{rtt:.3f} ms en aller-retour.",
        "Les pertes en espace libre augmentent de 6 dB chaque fois que la "
        "distance ou la fréquence est doublée.",
    ]

    hypotheses = [
        "Liaison en visibilité directe : pertes en espace libre (formule FSPL).",
        "Pertes atmosphériques additionnelles saisies par l'utilisateur "
        "(pas de modèle de pluie).",
        "Retard calculé avec la vitesse de la lumière dans le vide.",
        "Schéma illustratif : distance en échelle logarithmique, "
        "non à l'échelle réelle.",
        "Gains d'antenne, dépointage et effet Doppler non pris en compte.",
    ]

    # Affichés dans la barre latérale, juste sous les paramètres
    afficher_infos_sidebar(interpretation, hypotheses)