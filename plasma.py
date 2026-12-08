import streamlit as st
import numpy as np
import plotly.graph_objects as go

from sidebar_info import afficher_infos_sidebar


# =====================================================
# 1. CONSTANTES PHYSIQUES
# =====================================================

C = 299792458
E = 1.602176634e-19
EPS0 = 8.8541878128e-12
ME = 9.1093837e-31


# =====================================================
# 2. CALCULS PHYSIQUES
# =====================================================

def frequence_plasma(ne):
    return np.sqrt(ne * E**2 / (EPS0 * ME)) / (2 * np.pi)


def calcul_permittivite(ne, f):
    fp = frequence_plasma(ne)
    return 1 - (fp / f)**2


def calcul_champ(ne, f_mhz, epaisseur_km, alpha_supp=0, Ez0=10):

    f = f_mhz * 1e6
    epaisseur_m = epaisseur_km * 1000

    fp = frequence_plasma(ne)
    epsilon = calcul_permittivite(ne, f)
    k0 = 2 * np.pi * f / C

    z = np.linspace(0, epaisseur_m, 1000)
    z_km = z / 1000

    longueur_onde = None
    penetration = None
    alpha_theorique = 0
    alpha_supp_m = alpha_supp / 1000

    if epsilon > 1e-10:
        k = k0 * np.sqrt(epsilon)
        longueur_onde = 2 * np.pi / k
        alpha_total = alpha_supp_m
        etat = "Propagation possible"

    elif epsilon < -1e-10:
        alpha_theorique = k0 * np.sqrt(-epsilon)
        penetration = 1 / alpha_theorique
        alpha_total = alpha_theorique + alpha_supp_m
        etat = "Onde évanescente"

    else:
        alpha_total = alpha_supp_m
        etat = "Fréquence de coupure"

    champ = Ez0 * np.exp(-alpha_total * z)

    return (fp, epsilon, z_km, champ, etat,
            longueur_onde, penetration, alpha_theorique)


# =====================================================
# 2b. THÈME CLAIR (identique à la page d'accueil)
# =====================================================

BLEU = "#0b4fd1"
VERT = "#16a34a"
ORANGE = "#e07b00"
VIOLET = "#6d28d9"
ROUGE = "#d62728"

TEXTE = "#10233f"
MARINE = "#0b2a5b"


def style_page_claire():
    """Fond clair, titres bleu marine, panneaux bleu clair, comme l'accueil."""
    st.markdown("""
    <style>

    /* Fond clair */
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"] {
        background: #f4f8fd !important;
    }

    [data-testid="stMainBlockContainer"],
    .block-container {
        max-width: 1250px;
    }

    /* Texte sombre dans la zone principale */
    [data-testid="stMainBlockContainer"] p,
    [data-testid="stMainBlockContainer"] li,
    [data-testid="stMainBlockContainer"] label,
    [data-testid="stMainBlockContainer"] strong,
    [data-testid="stMainBlockContainer"] .katex,
    [data-testid="stMainBlockContainer"] summary span:not([data-testid="stIconMaterial"]) {
        color: #10233f !important;
    }

    [data-testid="stMainBlockContainer"] h1,
    [data-testid="stMainBlockContainer"] h2,
    [data-testid="stMainBlockContainer"] h3,
    [data-testid="stMainBlockContainer"] h4 {
        color: #0b2a5b !important;
        font-weight: 700 !important;
    }

    [data-testid="stMainBlockContainer"] h2 { font-size: 1.3rem !important; }
    [data-testid="stMainBlockContainer"] h3 { font-size: 1.1rem !important; }

    [data-testid="stMainBlockContainer"] [data-testid="stCaptionContainer"],
    [data-testid="stMainBlockContainer"] [data-testid="stCaptionContainer"] p {
        color: #3a5a8c !important;
    }

    [data-testid="stMainBlockContainer"] hr {
        border-color: rgba(11, 42, 91, 0.25) !important;
    }

    /* Bandeau de titre (autres pages) */
    .page-hero {
        border-radius: 16px;
        padding: 16px 26px;
        margin-bottom: 8px;
        background: linear-gradient(120deg, #08215a 0%, #0b3d9e 60%, #0b57d0 100%);
    }
    .page-hero .e {
        font-size: 0.9rem; font-weight: 600; letter-spacing: 1px;
        color: #9fd0ff !important; margin-bottom: 4px;
    }
    .page-hero .h {
        font-family: 'Poppins', 'Segoe UI', sans-serif !important;
        font-size: 1.45rem; font-weight: 700; line-height: 1.3;
        color: #ffffff !important;
    }
    .page-hero .trait {
        width: 70px; height: 4px; border-radius: 4px;
        background: #22b8ff; margin: 8px 0 10px 0;
    }
    .page-hero .d {
        font-size: 0.95rem; line-height: 1.4; color: #e8f1ff !important;
    }

    /* Expanders (cartes bleu clair) */
    [data-testid="stMainBlockContainer"] [data-testid="stExpander"] {
        background: #e4efff !important;
        border: 1.5px solid #8ec0ff !important;
        border-radius: 14px !important;
    }
    [data-testid="stMainBlockContainer"] [data-testid="stExpander"] details,
    [data-testid="stMainBlockContainer"] [data-testid="stExpander"] summary {
        background: transparent !important;
        border: none !important;
    }

    /* Expander de la sidebar (paramètres) */
    [data-testid="stSidebar"] [data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.08) !important;
        border: 1px solid rgba(255, 255, 255, 0.25) !important;
        border-radius: 14px !important;
    }

    /* Graphiques dans des cartes blanches */
    [data-testid="stMainBlockContainer"] [data-testid="stPlotlyChart"] {
        background: #ffffff;
        border: 1.5px solid #8ec0ff;
        border-radius: 14px;
        padding: 6px;
        overflow: hidden;
    }

    /* ---------- Barre du haut ---------- */
    .top-bar {
        display: flex; align-items: center; justify-content: space-between;
        margin-bottom: 4px;
    }
    .top-left { display: flex; align-items: center; gap: 16px; }
    .top-sep { width: 2px; height: 44px; background: #0b2a5b; opacity: 0.25; }
    .top-titre {
        font-family: 'Poppins', 'Segoe UI', sans-serif !important;
        font-size: 1.9rem; font-weight: 700; color: #0b2a5b;
    }
    .top-pill {
        display: flex; align-items: center; gap: 10px;
        padding: 10px 22px; border-radius: 999px;
        background: linear-gradient(90deg, #0b4fd1, #0a2f8f);
        box-shadow: 0 6px 14px rgba(11, 79, 209, 0.25);
        font-weight: 600; font-size: 1rem; color: #ffffff;
    }

    /* ---------- Panneaux (en-tête bleu + corps clair) ---------- */
    .pn {
        border: 1.5px solid #8ec0ff; border-radius: 14px;
        overflow: hidden; background: #f4f9ff;
        box-shadow: 0 4px 12px rgba(11, 79, 209, 0.10);
    }
    .pn-h {
        display: flex; align-items: center; gap: 12px;
        padding: 10px 18px;
        background: linear-gradient(90deg, #0a2f8f 0%, #0b4fd1 70%, #3a86e8 100%);
        font-family: 'Poppins', 'Segoe UI', sans-serif !important;
        font-weight: 600; font-size: 1.15rem; color: #ffffff;
    }
    .pn-b { padding: 14px 16px; }
    .pn-b.haut { min-height: 262px; }
    .pn-b.bas { min-height: 150px; }
    .pn-titre {
        display: flex; align-items: center; gap: 10px;
        font-family: 'Poppins', 'Segoe UI', sans-serif !important;
        font-size: 1.15rem; font-weight: 700; color: #0b2a5b;
        margin-bottom: 12px;
    }

    /* Cartes de résultats (compactes : les textes ne passent plus à la ligne) */
    .rc-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
    }
    .rc {
        display: flex; align-items: center; gap: 10px;
        padding: 8px 12px; border-radius: 12px;
        border: 1.5px solid; min-height: 70px; box-sizing: border-box;
        min-width: 0;
    }
    .rc .ic { width: 38px; text-align: center; flex-shrink: 0; }
    .rc .ic svg { max-width: 34px; max-height: 34px; }
    .rc > div:last-child { min-width: 0; }
    .rc .lb {
        font-size: clamp(0.78rem, 0.95vw, 0.92rem); color: #10233f;
    }
    .rc .vl {
        font-family: 'Poppins', 'Segoe UI', sans-serif !important;
        font-size: clamp(1rem, 1.4vw, 1.45rem); font-weight: 700;
        line-height: 1.2; white-space: nowrap;
    }
    .rc.bleu   { background: #ffffff; border-color: #b9d6ff; }
    .rc.bleu .vl { color: #0b4fd1; }
    .rc.vert   { background: #e6f6ea; border-color: #a5dbb4; }
    .rc.vert .vl { color: #16a34a; }
    .rc.violet { background: #f1ecfb; border-color: #c9b8ee; }
    .rc.violet .vl { color: #6d28d9; }
    .rc.orange { background: #fff3e6; border-color: #f5c48a; }
    .rc.orange .vl { color: #e07b00; }

    /* Étude de propagation */
    .info-box {
        display: flex; gap: 12px; align-items: flex-start;
        padding: 12px 14px; border-radius: 12px;
        background: #e4efff; border: 1px solid #b9d6ff;
        font-size: 0.93rem; line-height: 1.4; color: #10233f;
        margin-bottom: 12px;
    }
    .etat-box {
        display: flex; align-items: center; justify-content: center; gap: 10px;
        padding: 12px 14px; border-radius: 12px; margin-bottom: 12px;
        border: 1.5px solid; font-family: 'Poppins', 'Segoe UI', sans-serif !important;
        font-weight: 700; font-size: 1.2rem;
    }
    .etat-box.vert   { background: #e6f6ea; border-color: #a5dbb4; color: #16a34a; }
    .etat-box.orange { background: #fff3e6; border-color: #f5c48a; color: #e07b00; }
    .etat-box.bleu   { background: #e4efff; border-color: #b9d6ff; color: #0b4fd1; }
    .val-label {
        display: flex; align-items: center; gap: 10px;
        font-size: 0.95rem; color: #10233f; margin-bottom: 4px;
    }
    .val-bar {
        text-align: center; padding: 8px; border-radius: 12px;
        border: 1.5px solid; font-family: 'Poppins', 'Segoe UI', sans-serif !important;
        font-weight: 700; font-size: 1.6rem;
    }
    .val-bar.vert   { background: #e6f6ea; border-color: #a5dbb4; color: #16a34a; }
    .val-bar.orange { background: #fff3e6; border-color: #f5c48a; color: #e07b00; }

    /* Listes à puces cochées */
    .chk { display: flex; gap: 10px; align-items: flex-start;
           font-size: 0.93rem; line-height: 1.4; color: #10233f; margin-bottom: 8px; }
    .chk svg { flex-shrink: 0; margin-top: 1px; }

    </style>
    """, unsafe_allow_html=True)


# =====================================================
# 2c. ICÔNES SVG
# =====================================================

def _svg(contenu, couleur="#ffffff", taille=26, remplir=False):
    fill = couleur if remplir else "none"
    return (
        f'<svg width="{taille}" height="{taille}" viewBox="0 0 24 24" '
        f'fill="{fill}" stroke="{couleur}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round" '
        f'xmlns="http://www.w3.org/2000/svg">{contenu}</svg>'
    )


def ic_pulse(c="#ffffff", t=26):
    return _svg('<polyline points="2,12 6,12 9,4 14,20 17,12 22,12"/>', c, t)


def ic_flask(c="#ffffff", t=28):
    return _svg('<path d="M9 2h6v2h-1v5l5 9a2 2 0 0 1-2 3H7a2 2 0 0 1-2-3l5-9V4H9z"/>',
                c, t, remplir=True)


def ic_plane(c="#ffffff", t=26):
    return _svg('<path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4z"/>', c, t)


def ic_bars(c="#0b2a5b", t=26):
    return _svg('<path d="M4 20V10h4v10zM10 20V4h4v16zM16 20v-7h4v7z"/>', c, t,
                remplir=True)


def ic_trend(c="#0b2a5b", t=24):
    return _svg('<polyline points="2,18 9,11 13,15 22,5"/>'
                '<polyline points="16,5 22,5 22,11"/>', c, t)


def ic_bulb(c="#ffffff", t=26):
    return _svg('<path d="M9 21h6M10 17h4M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z"/>',
                c, t)


def ic_list(c="#ffffff", t=26):
    return _svg('<path d="M9 6h12M9 12h12M9 18h12"/>'
                '<path d="M3 6h2M3 12h2M3 18h2"/>', c, t)


def ic_dots(c="#6d28d9", t=34):
    return _svg('<circle cx="6" cy="7" r="3"/><circle cx="18" cy="6" r="2.5"/>'
                '<circle cx="12" cy="13" r="3"/><circle cx="5" cy="19" r="2.5"/>'
                '<circle cx="19" cy="18" r="3"/>', c, t, remplir=True)


def ic_bolt(c="#f59e0b", t=34):
    return _svg('<path d="M13 2L4 14h6l-1 8 9-12h-6z"/>', c, t, remplir=True)


def ic_ruler(c="#16a34a", t=30):
    return (
        f'<svg width="{t}" height="{t}" viewBox="0 0 24 24" '
        f'xmlns="http://www.w3.org/2000/svg">'
        f'<g transform="rotate(-45 12 12)">'
        f'<rect x="0" y="8" width="24" height="8" rx="1.5" fill="{c}"/>'
        f'<path d="M5 8v3M9 8v4M13 8v3M17 8v4M21 8v3" stroke="#fff" stroke-width="1.4"/>'
        f'</g></svg>'
    )


def ic_info(c="#1f6fe5", t=26):
    return (
        f'<svg width="{t}" height="{t}" viewBox="0 0 24 24" '
        f'xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="12" cy="12" r="11" fill="{c}"/>'
        f'<rect x="10.8" y="10" width="2.4" height="8" rx="1" fill="#fff"/>'
        f'<circle cx="12" cy="6.8" r="1.5" fill="#fff"/></svg>'
    )


def ic_check(c="#1f6fe5", t=20):
    return (
        f'<svg width="{t}" height="{t}" viewBox="0 0 24 24" '
        f'xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="12" cy="12" r="11" fill="{c}"/>'
        f'<path d="M7 12.5l3.2 3.2L17 9" stroke="#fff" stroke-width="2.4" '
        f'fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    )


def ic_warn(c="#e07b00", t=26):
    return (
        f'<svg width="{t}" height="{t}" viewBox="0 0 24 24" '
        f'xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="12" cy="12" r="11" fill="{c}"/>'
        f'<rect x="10.8" y="5.5" width="2.4" height="8" rx="1" fill="#fff"/>'
        f'<circle cx="12" cy="17.3" r="1.5" fill="#fff"/></svg>'
    )


def ic_logo(t=56):
    return (
        f'<svg width="{t}" height="{t}" viewBox="0 0 64 64" '
        f'xmlns="http://www.w3.org/2000/svg" style="overflow:visible;">'
        f'<g transform="translate(32 32) rotate(-45) scale(0.8) translate(-32 -32)">'
        f'<rect x="26" y="18" width="12" height="28" rx="3" fill="#f5c26b"/>'
        f'<rect x="4" y="22" width="18" height="20" rx="2" fill="#2f9bff"/>'
        f'<rect x="42" y="22" width="18" height="20" rx="2" fill="#2f9bff"/>'
        f'<line x1="13" y1="22" x2="13" y2="42" stroke="#fff" stroke-width="1.5"/>'
        f'<line x1="51" y1="22" x2="51" y2="42" stroke="#fff" stroke-width="1.5"/>'
        f'<line x1="32" y1="18" x2="32" y2="8" stroke="#2f9bff" stroke-width="3"/>'
        f'<circle cx="32" cy="7" r="3" fill="#2f9bff"/></g></svg>'
    )


# =====================================================
# 2d. COMPOSANTS HTML
# =====================================================

def panneau(icone, titre, corps, classe_corps=""):
    return (
        '<div class="pn">'
        f'<div class="pn-h">{icone}<span>{titre}</span></div>'
        f'<div class="pn-b {classe_corps}">{corps}</div>'
        '</div>'
    )


def carte_resultat(icone, label, valeur, variante):
    return (
        f'<div class="rc {variante}">'
        f'<div class="ic">{icone}</div>'
        f'<div><div class="lb">{label}</div><div class="vl">{valeur}</div></div>'
        '</div>'
    )


def puces(elements):
    return "".join(
        f'<div class="chk">{ic_check()}<span>{texte}</span></div>'
        for texte in elements
    )


def bandeau(etiquette, titre, description):
    st.markdown(
        '<div class="page-hero">'
        f'<div class="e">{etiquette}</div>'
        f'<div class="h">{titre}</div>'
        '<div class="trait"></div>'
        f'<div class="d">{description}</div>'
        '</div>',
        unsafe_allow_html=True
    )


def carte(label, valeur, couleur):
    st.markdown(
        f'<div style="background:#e4efff;'
        f'border:1.5px solid #8ec0ff;border-left:6px solid {couleur};'
        f'border-radius:14px;'
        f'height:92px;box-sizing:border-box;padding:10px 16px;margin-bottom:12px;'
        f'display:flex;flex-direction:column;justify-content:center;'
        f'box-shadow:0 4px 12px rgba(11,79,209,0.12);">'
        f'<div style="font-size:0.85rem;font-weight:500;color:{TEXTE};">{label}</div>'
        f'<div style="font-family:Poppins,sans-serif;font-size:1.45rem;'
        f'font-weight:700;color:{couleur};">{valeur}</div>'
        f'</div>',
        unsafe_allow_html=True
    )


def _boite(texte, couleur):
    st.markdown(
        f'<div style="background:{couleur}1a;'
        f'border:1px solid {couleur};border-left:5px solid {couleur};'
        f'border-radius:10px;padding:12px 16px;margin-bottom:12px;'
        f'color:{MARINE};font-weight:600;">{texte}</div>',
        unsafe_allow_html=True
    )


def etat_succes(texte):
    _boite(texte, VERT)


def etat_alerte(texte):
    _boite(texte, ORANGE)


def etat_info(texte):
    _boite(texte, BLEU)


def style_figure(fig, titre, x, y, hauteur=430, marge_haut=70):
    """Style de graphique clair, partagé par les trois modes."""
    fig.update_layout(
        title=dict(text=titre, x=0.02, xanchor="left",
                   font=dict(size=15, color=MARINE)),
        xaxis_title=x,
        yaxis_title=y,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#ffffff",
        font=dict(color=TEXTE, family="Inter, Segoe UI, sans-serif"),
        height=hauteur,
        margin=dict(l=55, r=25, t=marge_haut, b=55),
        hovermode="x unified"
    )
    fig.update_xaxes(showgrid=True, gridcolor="rgba(11,42,91,0.12)",
                     zeroline=False, linecolor="rgba(11,42,91,0.4)")
    fig.update_yaxes(showgrid=True, gridcolor="rgba(11,42,91,0.12)",
                     zeroline=False, linecolor="rgba(11,42,91,0.4)")


CONFIG_PLOT = {
    "displayModeBar": True,
    "scrollZoom": True,
    "displaylogo": False
}


# =====================================================
# 3. INTERFACE PRINCIPALE
# =====================================================

def afficher_plasma():

    style_page_claire()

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
        '<div class="top-pill">' + ic_pulse("#ffffff", 22) + '<span>Mode Plasma</span></div>'
        '</div>',
        unsafe_allow_html=True
    )

    # -------------------------------------------------
    # PARAMÈTRES DU PLASMA (sidebar)
    # -------------------------------------------------

    with st.sidebar.expander("⚙️ Paramètres du plasma", expanded=True):

        st.markdown("**Configuration du plasma**")

        ne_exp = st.slider(
            "Densité électronique (log10)",
            9.0, 13.0, 11.0, 0.1
        )

        f_mhz = st.slider(
            "Fréquence de l'onde (MHz)",
            3.0, 10.0, 5.0, 0.1
        )

        epaisseur_km = st.slider(
            "Épaisseur de la couche (km)",
            1, 100, 20, 1
        )

        st.divider()

        st.markdown("**Champ électrique**")

        Ez0 = st.slider(
            "Amplitude initiale Ez0 (V/m)",
            0.0, 50.0, 10.0, 0.5
        )

        alpha_supp = st.slider(
            "Atténuation supplémentaire α (km⁻¹)",
            0.0, 0.5, 0.05, 0.01
        )

    ne = 10 ** ne_exp

    # -------------------------------------------------
    # CALCULS
    # -------------------------------------------------

    (fp, epsilon, z, champ, etat,
     longueur_onde, penetration, alpha_theorique) = calcul_champ(
        ne, f_mhz, epaisseur_km, alpha_supp, Ez0
    )

    fp_mhz = fp / 1e6

    # -------------------------------------------------
    # PANNEAUX DU HAUT : RÉSULTATS + PROPAGATION
    # -------------------------------------------------

    col_gauche, col_droite = st.columns([1.5, 1], gap="medium")

    with col_gauche:

        cartes = (
            '<div class="rc-grid">'
            + carte_resultat(ic_pulse("#0b4fd1", 38), "Fréquence plasma",
                             f"{fp_mhz:.3f} MHz", "bleu")
            + carte_resultat('<span style="font-size:1.8rem;font-weight:700;'
                             'line-height:1;color:#16a34a;">ε</span>',
                             "Permittivité relative", f"{epsilon:.4f}", "vert")
            + carte_resultat(ic_dots(), "Densité électronique",
                             f"{ne:.2e} m⁻³", "violet")
            + carte_resultat(ic_bolt(), "Atténuation",
                             f"{alpha_supp:.2f} km⁻¹", "orange")
            + '</div>'
        )

        corps = (
            '<div class="pn-titre">' + ic_bars("#0b2a5b", 26)
            + '<span>Résultats numériques</span></div>'
            + cartes
        )

        st.markdown(
            panneau(ic_flask("#ffffff", 28),
                    "Étude du champ électrique plasma", corps, "haut"),
            unsafe_allow_html=True
        )

    with col_droite:

        info = (
            '<div class="info-box">' + ic_info("#1f6fe5", 28)
            + '<span>La propagation des ondes dans le plasma dépend de sa '
              'permittivité et de sa densité électronique, ce qui influence '
              'la vitesse de phase et l\'atténuation du signal.</span></div>'
        )

        if epsilon > 1e-10:
            etat_html = (
                '<div class="etat-box vert">' + ic_check("#22c55e", 26)
                + '<span>Propagation possible</span></div>'
            )
            valeur = (
                '<div class="val-label">' + ic_ruler("#16a34a", 28)
                + "<span>Longueur d'onde</span></div>"
                + f'<div class="val-bar vert">{longueur_onde:.2f} m</div>'
            )

        elif epsilon < -1e-10:
            etat_html = (
                '<div class="etat-box orange">' + ic_warn("#e07b00", 26)
                + '<span>Onde évanescente</span></div>'
            )
            valeur = (
                '<div class="val-label">' + ic_ruler("#e07b00", 28)
                + "<span>Profondeur de pénétration</span></div>"
                + f'<div class="val-bar orange">{penetration:.2f} m</div>'
            )

        else:
            etat_html = (
                '<div class="etat-box bleu">' + ic_info("#1f6fe5", 26)
                + '<span>Fréquence de coupure</span></div>'
            )
            valeur = (
                '<div class="val-label"><span>Permittivité proche de zéro '
                '(εr ≈ 0)</span></div>'
            )

        st.markdown(
            panneau(ic_plane("#ffffff", 26), "Étude de propagation",
                    info + etat_html + valeur, "haut"),
            unsafe_allow_html=True
        )

    # -------------------------------------------------
    # PANNEAU DES GRAPHIQUES
    # -------------------------------------------------

    st.markdown(
        '<div class="pn" style="margin-top:6px;margin-bottom:-6px;'
        'border-bottom:none;border-radius:14px 14px 0 0;">'
        '<div class="pn-h">' + ic_pulse("#ffffff", 26)
        + '<span>Étude de propagation – Graphiques</span></div></div>',
        unsafe_allow_html=True
    )

    col_graph1, col_graph2 = st.columns(2, gap="medium")

    # ---------- GRAPHIQUE 1 : CHAMP ÉLECTRIQUE ----------

    with col_graph1:

        fig1 = go.Figure()

        if epsilon > 1e-10:

            f = f_mhz * 1e6
            k0 = 2 * np.pi * f / C
            k = k0 * np.sqrt(epsilon)
            longueur_onde = 2 * np.pi / k

            # Cinq longueurs d'onde maximum
            z_max = min(epaisseur_km * 1000, 5 * longueur_onde)
            z_graph = np.linspace(0, z_max, 1000)

            alpha = alpha_supp / 1000

            champ_normalise = np.exp(-alpha * z_graph) * np.cos(k * z_graph)

            fig1.add_trace(
                go.Scatter(
                    x=z_graph / 1000,
                    y=champ_normalise,
                    mode="lines",
                    name="Champ électrique",
                    line=dict(color=BLEU, width=2.5),
                    hovertemplate=
                    "Profondeur : %{x:.4f} km<br>"
                    "Champ normalisé : %{y:.4f}"
                    "<extra></extra>"
                )
            )

            fig1.update_yaxes(range=[-1.2, 1.2])

        else:

            if Ez0 > 0:
                champ_normalise = champ / Ez0
            else:
                champ_normalise = np.zeros_like(champ)

            fig1.add_trace(
                go.Scatter(
                    x=z,
                    y=champ_normalise,
                    mode="lines",
                    name="Champ évanescent",
                    line=dict(color=BLEU, width=2.5)
                )
            )

        fig1.add_hline(y=0, line_dash="dot", line_color="rgba(11,42,91,0.5)")

        style_figure(
            fig1,
            "Évolution du champ électrique",
            "Profondeur (km)",
            "Champ électrique normalisé"
        )
        fig1.update_layout(showlegend=False)

        st.plotly_chart(fig1, width="stretch", config=CONFIG_PLOT)

    # ---------- GRAPHIQUE 2 : PERMITTIVITÉ RELATIVE ----------

    with col_graph2:

        frequences_min = max(0.5, min(fp_mhz, f_mhz) * 0.5)
        frequences_max = max(12, fp_mhz * 1.4, f_mhz * 1.3)

        frequences_mhz = np.linspace(frequences_min, frequences_max, 1200)
        frequences_hz = frequences_mhz * 1e6

        epsilons = [calcul_permittivite(ne, f) for f in frequences_hz]

        fig2 = go.Figure()

        fig2.add_trace(
            go.Scatter(
                x=frequences_mhz,
                y=epsilons,
                mode="lines",
                name="Permittivité relative",
                line=dict(color=VERT, width=3),
                hovertemplate=
                "Fréquence : %{x:.2f} MHz<br>"
                "εr : %{y:.4f}<extra></extra>"
            )
        )

        # Lignes verticales (avec légende)
        fig2.add_trace(
            go.Scatter(
                x=[fp_mhz, fp_mhz], y=[-3, 1.2], mode="lines",
                name=f"fp = {fp_mhz:.2f} MHz",
                line=dict(color="#e53935", width=2, dash="dash"),
                hoverinfo="skip"
            )
        )
        fig2.add_trace(
            go.Scatter(
                x=[f_mhz, f_mhz], y=[-3, 1.2], mode="lines",
                name=f"f = {f_mhz:.2f} MHz",
                line=dict(color="#1f6fe5", width=2, dash="dash"),
                hoverinfo="skip"
            )
        )

        fig2.add_hline(y=0, line_color="rgba(214,39,40,0.6)",
                       line_dash="dot", line_width=1.5)

        fig2.add_annotation(
            xref="paper", yref="y", x=0.97, y=0,
            text="Coupure (εr = 0)", showarrow=False,
            xanchor="right", yanchor="middle",
            font=dict(color="#d62728", size=13),
            bgcolor="#fdecec", bordercolor="#d62728", borderwidth=1.5,
            borderpad=5
        )

        style_figure(
            fig2,
            "Permittivité relative en fonction de la fréquence",
            "Fréquence (MHz)",
            "Permittivité relative εr",
            marge_haut=95
        )
        fig2.update_layout(
            showlegend=True,
            hovermode="closest",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.0,
                xanchor="left",
                x=0.0
            )
        )

        fig2.update_xaxes(range=[frequences_min, frequences_max])
        fig2.update_yaxes(range=[-3, 1.2], dtick=0.5)

        st.plotly_chart(fig2, width="stretch", config=CONFIG_PLOT)

    # -------------------------------------------------
    # INTERPRÉTATION + HYPOTHÈSES (dans la sidebar, sous les paramètres)
    # -------------------------------------------------

    if epsilon > 1e-10:
        interpretation = [
            f"Le champ électrique est oscillatoire dans le plasma : "
            f"l'onde se propage (f = {f_mhz:.2f} MHz > "
            f"fp = {fp_mhz:.2f} MHz).",
            f"La permittivité relative εr = {epsilon:.4f} est inférieure à 1 : "
            f"la vitesse de phase dépasse c, tandis que la vitesse de groupe "
            f"reste inférieure à c.",
        ]
    elif epsilon < -1e-10:
        interpretation = [
            f"La permittivité relative εr = {epsilon:.4f} est négative : "
            f"l'onde est évanescente (f = {f_mhz:.2f} MHz < "
            f"fp = {fp_mhz:.2f} MHz).",
            f"Le champ décroît exponentiellement dans le plasma, avec une "
            f"profondeur de pénétration d'environ {penetration:.2f} m.",
        ]
    else:
        interpretation = [
            "La fréquence de l'onde est proche de la fréquence plasma : "
            "le milieu se trouve à la coupure (εr ≈ 0).",
        ]

    if alpha_supp <= 0.1:
        interpretation.append(
            f"L'atténuation supplémentaire α = {alpha_supp:.2f} km⁻¹ est "
            f"faible : le signal conserve une amplitude régulière."
        )
    else:
        interpretation.append(
            f"L'atténuation supplémentaire α = {alpha_supp:.2f} km⁻¹ est "
            f"notable : l'amplitude diminue sensiblement avec la profondeur."
        )

    hypotheses = [
        "Plasma froid, homogène et non magnétisé.",
        "Plasma supposé sans collisions, permittivité relative réelle.",
        "α représente une atténuation supplémentaire de l'amplitude du champ.",
        "Les réflexions aux interfaces ne sont pas prises en compte.",
        "Pas de variation spatiale de la densité électronique.",
    ]

    afficher_infos_sidebar(interpretation, hypotheses)