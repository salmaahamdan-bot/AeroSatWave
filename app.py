import streamlit as st

from plasma import afficher_plasma
from propagation import afficher_satellite
from comparaison import afficher_comparaison
from apropos import afficher_apropos


# =====================================================
# CONFIGURATION DE L'APPLICATION
# =====================================================

NOM_APP = "AeroSatWave"

st.set_page_config(
    page_title=NOM_APP,
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# ICÔNES SVG (remplacent les emojis)
# =====================================================

def svg(contenu, taille=40):
    return (
        f'<svg width="{taille}" height="{taille}" viewBox="0 0 64 64" '
        f'xmlns="http://www.w3.org/2000/svg" '
        f'style="vertical-align:middle;flex-shrink:0;overflow:visible;">{contenu}</svg>'
    )


ICON_SATELLITE = (
    '<g transform="translate(32 32) rotate(-45) scale(0.8) translate(-32 -32)">'
    '<rect x="26" y="18" width="12" height="28" rx="3" fill="#f5c26b"/>'
    '<rect x="4" y="22" width="18" height="20" rx="2" fill="#2f9bff"/>'
    '<rect x="42" y="22" width="18" height="20" rx="2" fill="#2f9bff"/>'
    '<line x1="13" y1="22" x2="13" y2="42" stroke="#fff" stroke-width="1.5"/>'
    '<line x1="51" y1="22" x2="51" y2="42" stroke="#fff" stroke-width="1.5"/>'
    '<line x1="32" y1="18" x2="32" y2="8" stroke="#dfe9ff" stroke-width="3"/>'
    '<circle cx="32" cy="7" r="3" fill="#dfe9ff"/>'
    '</g>'
)

ICON_USERS = (
    '<circle cx="24" cy="20" r="9" fill="#ffffff"/>'
    '<path d="M6 52c0-12 8-18 18-18s18 6 18 18z" fill="#ffffff"/>'
    '<circle cx="44" cy="24" r="8" fill="#9fd0ff"/>'
    '<path d="M36 52c0-9 5-15 13-15s11 5 11 15z" fill="#9fd0ff"/>'
)

ICON_USERS_DARK = (
    '<circle cx="24" cy="20" r="9" fill="#10335f"/>'
    '<path d="M6 52c0-12 8-18 18-18s18 6 18 18z" fill="#10335f"/>'
    '<circle cx="44" cy="24" r="8" fill="#3a6fb5"/>'
    '<path d="M36 52c0-9 5-15 13-15s11 5 11 15z" fill="#3a6fb5"/>'
)

ICON_TARGET = (
    '<circle cx="30" cy="34" r="24" fill="#e02424"/>'
    '<circle cx="30" cy="34" r="17" fill="#ffffff"/>'
    '<circle cx="30" cy="34" r="10" fill="#e02424"/>'
    '<circle cx="30" cy="34" r="4" fill="#ffffff"/>'
    '<line x1="30" y1="34" x2="56" y2="8" stroke="#1d6fe0" stroke-width="5" '
    'stroke-linecap="round"/>'
)

ICON_CALENDAR = (
    '<rect x="8" y="12" width="48" height="44" rx="6" fill="#10335f"/>'
    '<rect x="8" y="12" width="48" height="13" rx="6" fill="#0b2a5b"/>'
    '<rect x="18" y="6" width="5" height="12" rx="2" fill="#10335f"/>'
    '<rect x="41" y="6" width="5" height="12" rx="2" fill="#10335f"/>'
    '<rect x="16" y="32" width="8" height="7" fill="#ffffff"/>'
    '<rect x="28" y="32" width="8" height="7" fill="#ffffff"/>'
    '<rect x="40" y="32" width="8" height="7" fill="#ffffff"/>'
    '<rect x="16" y="43" width="8" height="7" fill="#ffffff"/>'
    '<rect x="28" y="43" width="8" height="7" fill="#ffffff"/>'
)

ICON_PLASMA = (
    '<circle cx="32" cy="32" r="27" fill="none" stroke="#22b8ff" stroke-width="6"/>'
    '<path d="M26 20 L46 32 L26 44Z" fill="#ffffff"/>'
)

ICON_CHART = (
    '<rect x="8" y="34" width="12" height="22" rx="2" fill="#34c759"/>'
    '<rect x="26" y="20" width="12" height="36" rx="2" fill="#e8b79a"/>'
    '<rect x="44" y="8" width="12" height="48" rx="2" fill="#ff7a2f"/>'
)

ICON_CHEVRON = (
    '<path d="M22 12 L42 32 L22 52" stroke="#ffffff" stroke-width="8" '
    'fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
)

ICON_COMPASS = (
    '<circle cx="32" cy="32" r="26" fill="none" stroke="#ffffff" stroke-width="5"/>'
    '<path d="M43 21 L37 38 L21 43 L27 26Z" fill="#ffffff"/>'
)

# Terre en bas de la sidebar
EARTH = (
    '<svg width="100%" viewBox="0 0 300 90" xmlns="http://www.w3.org/2000/svg" '
    'style="display:block;margin-top:22px;">'
    '<defs><radialGradient id="side-earth" cx="50%" cy="100%" r="80%">'
    '<stop offset="0" stop-color="#3da0ff"/>'
    '<stop offset="1" stop-color="#0a2a6b"/></radialGradient></defs>'
    '<ellipse cx="150" cy="150" rx="210" ry="110" fill="url(#side-earth)"/>'
    '<ellipse cx="150" cy="150" rx="210" ry="110" fill="none" '
    'stroke="#7cc4ff" stroke-width="2" opacity="0.8"/>'
    '<circle cx="40" cy="20" r="1.5" fill="#fff"/>'
    '<circle cx="250" cy="30" r="1.5" fill="#fff"/>'
    '<circle cx="220" cy="12" r="1" fill="#fff"/>'
    '<circle cx="95" cy="30" r="1" fill="#fff"/>'
    '</svg>'
)

# Illustration de la bannière (avion + satellite + Terre)
HERO_SVG = (
    '<svg class="hero-art" viewBox="0 0 560 300" preserveAspectRatio="xMaxYMax slice" '
    'xmlns="http://www.w3.org/2000/svg">'
    '<defs><linearGradient id="hero-earth" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#3da0ff"/>'
    '<stop offset="1" stop-color="#0a2f7a"/></linearGradient></defs>'
    '<circle cx="60" cy="40" r="1.8" fill="#fff"/>'
    '<circle cx="200" cy="25" r="1.4" fill="#fff"/>'
    '<circle cx="410" cy="30" r="1.6" fill="#fff"/>'
    '<circle cx="530" cy="130" r="1.4" fill="#fff"/>'
    '<circle cx="120" cy="110" r="1.2" fill="#fff"/>'
    '<ellipse cx="380" cy="420" rx="360" ry="190" fill="url(#hero-earth)"/>'
    '<ellipse cx="380" cy="420" rx="360" ry="190" fill="none" '
    'stroke="#9fd6ff" stroke-width="3" opacity="0.8"/>'
    # satellite
    '<g transform="translate(480 58) rotate(-30)">'
    '<rect x="-8" y="-12" width="16" height="24" rx="3" fill="#cfd8e6"/>'
    '<rect x="-52" y="-9" width="40" height="18" fill="#2f6fd0"/>'
    '<rect x="12" y="-9" width="40" height="18" fill="#2f6fd0"/>'
    '<line x1="-32" y1="-9" x2="-32" y2="9" stroke="#9fd0ff" stroke-width="1"/>'
    '<line x1="32" y1="-9" x2="32" y2="9" stroke="#9fd0ff" stroke-width="1"/>'
    '<line x1="0" y1="-12" x2="0" y2="-22" stroke="#cfd8e6" stroke-width="2"/>'
    '</g>'
    # avion
    '<g transform="translate(330 150) rotate(-14)">'
    '<path d="M-20 -4 L-75 -52 L-48 -52 L35 -4Z" fill="#dfe9f7"/>'
    '<path d="M-20 4 L-70 56 L-42 56 L38 4Z" fill="#b9cce6"/>'
    '<ellipse cx="0" cy="0" rx="110" ry="12" fill="#f4f8fd"/>'
    '<path d="M-100 -4 L-120 -38 L-103 -38 L-72 -4Z" fill="#2f9bff"/>'
    '<ellipse cx="-30" cy="-20" rx="14" ry="5" fill="#8aa4c8"/>'
    '<ellipse cx="-24" cy="26" rx="14" ry="5" fill="#8aa4c8"/>'
    '<line x1="-70" y1="-3" x2="85" y2="-3" stroke="#9db3d3" '
    'stroke-width="2" stroke-dasharray="3 5"/>'
    '</g>'
    '</svg>'
)


# =====================================================
# STYLE GLOBAL (appliqué à TOUTES les pages)
# =====================================================

def style_global():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@500;600;700;800&display=swap');

    /* Fond principal sombre */
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"] {
        background: #070d1c !important;
    }

    /* Sidebar bleu marine */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1b3a 0%, #0b2a5b 100%) !important;
    }

    /* Texte blanc */
    [data-testid="stAppViewContainer"] h1,
    [data-testid="stAppViewContainer"] h2,
    [data-testid="stAppViewContainer"] h3,
    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] li,
    [data-testid="stAppViewContainer"] label,
    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }

    /* Boîtes st.info / st.success / st.warning en mode sombre */
    [data-testid="stAlert"] {
        background: rgba(74, 163, 255, 0.15) !important;
        border: 1px solid #4aa3ff !important;
        border-radius: 10px !important;
    }

    hr {
        border-color: rgba(255, 255, 255, 0.25) !important;
        margin: 0.8rem 0 !important;
    }

    /* ---------- Mise en page compacte ---------- */
    [data-testid="stMainBlockContainer"],
    .block-container {
        padding-top: 2.5rem !important;
        padding-bottom: 1rem !important;
    }
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] {
        gap: 0.8rem !important;
    }
    [data-testid="stSidebarUserContent"] {
        padding-top: 1rem !important;
    }
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        gap: 0.7rem !important;
    }

    /* Titres des pages (hors accueil) */
    [data-testid="stAppViewContainer"] h1 {
        font-size: 1.9rem !important;
        padding: 0 0 0.3rem 0 !important;
    }
    [data-testid="stAppViewContainer"] h2 {
        font-size: 1.4rem !important;
        padding: 0.3rem 0 !important;
    }
    [data-testid="stAppViewContainer"] h3 {
        font-size: 1.15rem !important;
        padding: 0.2rem 0 !important;
    }

    /* ---------- Sidebar : en-tête et logo ---------- */
    .side-head {
        text-align: center;
        font-size: 1.2rem;
        font-weight: 700;
        line-height: 1.4;
        padding-bottom: 14px;
        border-bottom: 1px solid rgba(255,255,255,0.25);
        margin-bottom: 14px;
    }
    .side-logo {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 14px;
        border-radius: 14px;
        border-left: 4px solid #ffffff;
        background: rgba(255,255,255,0.12);
        margin-bottom: 10px;
    }
    .side-logo .nom { font-size: 1.7rem; font-weight: 700; line-height: 1; letter-spacing: 1px; }
    .side-logo .sous { font-size: 0.85rem; font-weight: 500; }

    .side-nav {
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 1.3rem;
        font-weight: 700;
        margin: 10px 0 4px 0;
    }

    /* ---------- Polices professionnelles ---------- */
    html, body, .stApp,
    .stApp p, .stApp li, .stApp label, .stApp div,
    .stApp button, .stApp input, .stApp textarea,
    .stApp table, .stApp td, .stApp th, .stApp a,
    .stApp span:not([data-testid="stIconMaterial"]):not(.material-icons) {
        font-family: 'Inter', 'Segoe UI', sans-serif !important;
    }

    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp .side-head, .stApp .side-logo .nom, .stApp .side-nav,
    .stApp .home-titre, .stApp .hero-txt .h, .stApp .hc-t, .stApp .hb-t {
        font-family: 'Poppins', 'Segoe UI', sans-serif !important;
        letter-spacing: 0.2px;
    }

    /* ---------- Tout visible sans défiler ---------- */
    [data-testid="stHeader"] { height: 2.5rem !important; }
    [data-testid="stMainBlockContainer"],
    .block-container {
        padding-top: 3rem !important;
        padding-bottom: 0.5rem !important;
    }
    [data-testid="stSidebarHeader"] {
        height: 2rem !important;
        padding: 0 !important;
    }
    [data-testid="stSidebarUserContent"] {
        padding-top: 0.2rem !important;
        padding-bottom: 0.5rem !important;
    }
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
        gap: 0.3rem !important;
    }

    /* Sidebar compacte */
    .side-head {
        font-size: 1rem !important;
        line-height: 1.3 !important;
        padding-bottom: 8px !important;
        margin-bottom: 8px !important;
    }
    .side-head svg { width: 32px !important; height: 32px !important; }
    .side-logo { padding: 8px 12px !important; margin-bottom: 4px !important; }
    .side-logo svg { width: 36px !important; height: 36px !important; }
    .side-logo .nom { font-size: 1.2rem !important; letter-spacing: 0.3px !important; }
    .side-logo .sous { font-size: 0.78rem !important; }
    .side-nav { font-size: 1.1rem !important; }
    .side-nav svg { width: 22px !important; height: 22px !important; }

    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        font-size: 0.85rem !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] { gap: 0.1rem !important; }
    [data-testid="stSidebar"] [role="radiogroup"] label p {
        font-size: 0.92rem !important;
    }
    [data-testid="stSidebar"] hr { margin: 0.9rem 0 0.7rem 0 !important; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        font-size: 0.78rem !important;
        margin: 0 !important;
        padding-top: 4px !important;
    }

    /* =====================================================
       MENU DE NAVIGATION (sidebar) : style maquette
       ===================================================== */

    /* Masquer le rond radio natif de Streamlit */
    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
        display: none !important;
    }

    /* Pastille ronde blanche avec icône */
    [data-testid="stSidebar"] [role="radiogroup"] label p::before {
        content: "" !important;
        display: inline-block !important;
        width: 30px !important;
        height: 30px !important;
        margin-right: 12px !important;
        border-radius: 50% !important;
        background-color: #ffffff !important;
        background-repeat: no-repeat !important;
        background-position: center !important;
        background-size: 58% !important;
        vertical-align: middle !important;
    }

    /* Élément actif : pastille bleue pleine largeur */
    [data-testid="stSidebar"] [role="radiogroup"] label {
        width: 100% !important;
        padding: 5px 10px !important;
        border-radius: 999px !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background: #1f6fe5 !important;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p::before {
        background-color: #ffffff !important;
        box-shadow: 0 0 0 3px rgba(255,255,255,0.35);
    }

    /* Icônes sombres à l'intérieur des pastilles */
    [data-testid="stSidebar"] [role="radiogroup"] > :nth-child(1) p::before {
        background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M12 3L2 12h3v8h5v-6h4v6h5v-8h3z' fill='%231f6fe5'/%3E%3C/svg%3E");
    }
    [data-testid="stSidebar"] [role="radiogroup"] > :nth-child(2) p::before {
        background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M9 2h6v2h-1v5l5 9a2 2 0 0 1-2 3H7a2 2 0 0 1-2-3l5-9V4H9z' fill='%230b2a5b'/%3E%3C/svg%3E");
    }
    [data-testid="stSidebar"] [role="radiogroup"] > :nth-child(3) p::before {
        background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cg transform='rotate(-45 12 12)' fill='%230b2a5b'%3E%3Crect x='9' y='7' width='6' height='10' rx='1'/%3E%3Crect x='1' y='9' width='6' height='6'/%3E%3Crect x='17' y='9' width='6' height='6'/%3E%3C/g%3E%3C/svg%3E");
    }
    [data-testid="stSidebar"] [role="radiogroup"] > :nth-child(4) p::before {
        background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M4 20V10h4v10zM10 20V4h4v16zM16 20v-7h4v7z' fill='%230b2a5b'/%3E%3C/svg%3E");
    }
    [data-testid="stSidebar"] [role="radiogroup"] > :nth-child(5) p::before {
        background-image: url("data:image/svg+xml;utf8,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Ccircle cx='12' cy='12' r='10' fill='%230b2a5b'/%3E%3Crect x='11' y='10' width='2' height='7' fill='white'/%3E%3Ccircle cx='12' cy='7' r='1.5' fill='white'/%3E%3C/svg%3E");
    }

    /* Espacement du titre "Navigation" (plus de chevauchement) */
    .side-nav {
        margin: 16px 0 10px 0 !important;
    }
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
        margin-top: 6px !important;
        margin-bottom: 8px !important;
    }

    /* En-tête des "Paramètres" (expander) : toujours bleu, jamais blanc */
    [data-testid="stSidebar"][data-testid="stSidebar"] [data-testid="stExpander"] details > summary,
    [data-testid="stSidebar"][data-testid="stSidebar"] [data-testid="stExpander"] details > summary:hover,
    [data-testid="stSidebar"][data-testid="stSidebar"] [data-testid="stExpander"] details > summary:focus,
    [data-testid="stSidebar"][data-testid="stSidebar"] [data-testid="stExpander"] details > summary:active,
    [data-testid="stSidebar"][data-testid="stSidebar"] [data-testid="stExpander"] details[open] > summary {
        background: #1f4f9e !important;
        background-color: #1f4f9e !important;
        color: #ffffff !important;
        border-radius: 10px 10px 0 0 !important;
    }
    [data-testid="stSidebar"][data-testid="stSidebar"] [data-testid="stExpander"] details > summary * {
        background: transparent !important;
        color: #ffffff !important;
    }
    [data-testid="stSidebar"] [data-testid="stExpander"] details {
        border: 1px solid #4aa3ff !important;
        border-radius: 10px !important;
        background: transparent !important;
    }

    /* Listes déroulantes sombres dans la sidebar (tous les modes) */
    [data-testid="stSidebar"] [data-baseweb="select"],
    [data-testid="stSidebar"] [data-baseweb="select"] div,
    [data-testid="stSidebar"] [data-testid="stSelectbox"] div[role="combobox"],
    [data-testid="stSidebar"] [data-testid="stSelectbox"] input {
        background: #0d1b3a !important;
        background-color: #0d1b3a !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        border-color: #4aa3ff !important;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] svg { fill: #ffffff !important; }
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

    /* Terre en bas plus grande */
    [data-testid="stSidebar"] svg[viewBox="0 0 300 90"] {
        margin-top: 18px !important;
        max-height: none !important;
    }

    </style>
    """, unsafe_allow_html=True)


# =====================================================
# STYLE DE LA PAGE ACCUEIL (fond clair, comme la maquette)
# =====================================================

def style_accueil():
    st.markdown("""
    <style>

    /* Fond clair uniquement sur l'accueil */
    [data-testid="stAppViewContainer"],
    [data-testid="stHeader"] {
        background: #f4f8fd !important;
    }

    /* Titre */
    .home-titre {
        display: flex;
        align-items: center;
        gap: 18px;
        font-size: 2.3rem;
        font-weight: 700;
        color: #0b2a5b;
        margin: 0 0 14px 0;
    }

    /* Bannière */
    .home-hero {
        position: relative;
        overflow: hidden;
        border-radius: 18px;
        padding: 26px 34px;
        min-height: 230px;
        background: linear-gradient(120deg, #08215a 0%, #0b3d9e 60%, #0b57d0 100%);
    }
    .hero-txt { position: relative; z-index: 2; max-width: 60%; }
    .hero-txt .h { font-size: 1.7rem; font-weight: 700; line-height: 1.3; color: #ffffff; }
    .hero-txt .trait {
        width: 70px; height: 4px; border-radius: 4px;
        background: #22b8ff; margin: 12px 0 14px 0;
    }
    .hero-txt .d { font-size: 1rem; line-height: 1.5; color: #e8f1ff; margin-bottom: 8px; }
    .hero-art {
        position: absolute; right: 0; bottom: 0;
        height: 100%; width: 52%; z-index: 1;
    }

    /* Carte "À propos du projet" */
    .home-card {
        display: flex;
        align-items: center;
        gap: 22px;
        border: 1.5px solid #8ec0ff;
        border-radius: 16px;
        background: #e4efff;
        padding: 18px 26px;
        margin: 18px 0;
    }
    .hc-sep { width: 2px; align-self: stretch; background: #0b2a5b; opacity: 0.5; }
    .hc-t { font-size: 1.5rem; font-weight: 700; color: #0b2a5b; margin-bottom: 8px; }
    .hc-l {
        display: flex; align-items: center; gap: 12px;
        font-size: 1.05rem; color: #10233f; margin-top: 6px;
    }
    .hc-nom { color: #0b4fd1; font-weight: 700; }

    /* Boutons du bas */
    .home-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 18px;
    }
    .home-btn {
        display: flex;
        align-items: center;
        gap: 14px;
        height: 70px;
        padding: 0 22px;
        border-radius: 14px;
        background: linear-gradient(90deg, #0b4fd1, #0a2f8f);
        box-shadow: 0 6px 14px rgba(11, 79, 209, 0.25);
        text-decoration: none !important;
        transition: all 0.2s;
    }
    .home-btn, .home-btn * { color: #ffffff !important; }
    .hb-t { flex: 1; font-size: 1.15rem; font-weight: 700; }
    .home-btn:hover {
        background: linear-gradient(90deg, #5fb4ff, #3a86e8);
        transform: translateY(-2px);
    }

    /* ---------- Accueil compact ---------- */
    .home-titre { font-size: 1.9rem !important; margin: 0 0 8px 0 !important; gap: 14px !important; }
    .home-titre svg { width: 44px !important; height: 44px !important; }

    .home-hero { padding: 16px 26px !important; min-height: 0 !important; border-radius: 16px !important; }
    .hero-txt .h { font-size: 1.35rem !important; }
    .hero-txt .trait { margin: 8px 0 10px 0 !important; }
    .hero-txt .d { font-size: 0.92rem !important; line-height: 1.4 !important; margin-bottom: 4px !important; }

    .home-card { padding: 10px 22px !important; margin: 10px 0 !important; gap: 18px !important; }
    .home-card > div:first-child svg { width: 60px !important; height: 60px !important; }
    .hc-t { font-size: 1.2rem !important; margin-bottom: 4px !important; }
    .hc-l { font-size: 0.95rem !important; margin-top: 3px !important; }
    .hc-l svg { width: 24px !important; height: 24px !important; }

    .home-grid { gap: 14px !important; }
    .home-btn { height: 54px !important; padding: 0 18px !important; }
    .home-btn svg:first-of-type { width: 32px !important; height: 32px !important; }
    .hb-t { font-size: 1.05rem !important; }

    </style>
    """, unsafe_allow_html=True)


def bouton_accueil(cible, icone, texte):
    return (
        '<a class="home-btn" href="?page=' + cible + '" target="_self">'
        + svg(icone, 42)
        + '<span class="hb-t">' + texte + '</span>'
        + svg(ICON_CHEVRON, 20)
        + '</a>'
    )


style_global()


# =====================================================
# NAVIGATION (liens des cartes -> page)
# =====================================================

# Les noms ci-dessous sont utilisés PARTOUT (menu, liens, affichage).
# Ils doivent rester exactement identiques.
PAGE_ACCUEIL = "Accueil"
PAGE_PLASMA = "Mode 1 : Plasma"
PAGE_SATELLITE = "Mode 2 : Satellite"
PAGE_COMPARAISON = "Comparaison"
PAGE_APROPOS = "À propos"

PAGES = [
    PAGE_ACCUEIL,
    PAGE_PLASMA,
    PAGE_SATELLITE,
    PAGE_COMPARAISON,
    PAGE_APROPOS
]

LIENS = {
    "plasma": PAGE_PLASMA,
    "satellite": PAGE_SATELLITE,
    "comparaison": PAGE_COMPARAISON
}

if "page" not in st.session_state:
    st.session_state["page"] = PAGE_ACCUEIL

# Si on arrive via un clic sur une carte (?page=...)
demande = st.query_params.get("page")
if demande in LIENS:
    st.session_state["page"] = LIENS[demande]
    st.query_params.clear()


# =====================================================
# MENU DE NAVIGATION (sidebar)
# =====================================================

st.sidebar.markdown(
    '<div class="side-head">'
    + svg(ICON_USERS, 46)
    + '<br>Salma Hamdan &amp;<br>Ferdaous Daoud</div>'
    '<div class="side-logo">'
    + svg(ICON_SATELLITE, 46)
    + f'<div><div class="nom">{NOM_APP}</div>'
    '<div class="sous">Simulation interactive</div></div></div>',
    unsafe_allow_html=True
)

st.sidebar.markdown(
    '<div class="side-nav">' + svg(ICON_COMPASS, 28)
    + '<span>Navigation</span></div>',
    unsafe_allow_html=True
)

page = st.sidebar.radio(
    "Choisir un espace de simulation :",
    PAGES,
    key="page"
)

# NB : le pied de page de la sidebar (séparateur, textes, Terre) est
# affiché tout à la fin du fichier, pour que les paramètres de chaque
# mode apparaissent juste après le menu.


# =====================================================
# PAGE ACCUEIL
# =====================================================

if page == PAGE_ACCUEIL:

    style_accueil()

    # Titre
    st.markdown(
        '<div class="home-titre">'
        + svg(ICON_SATELLITE, 56)
        + f'<span>{NOM_APP}</span></div>',
        unsafe_allow_html=True
    )

    # Bannière
    st.markdown(
        '<div class="home-hero">'
        '<div class="hero-txt">'
        '<div class="h">Propagation des ondes électromagnétiques '
        'entre un avion et un satellite</div>'
        '<div class="trait"></div>'
        '<div class="d">Bienvenue dans notre application de simulation.</div>'
        '<div class="d">Ce projet étudie l\'influence de la fréquence, '
        'du plasma ionosphérique et des pertes de propagation '
        'sur une liaison de communication avion-satellite.</div>'
        '</div>'
        + HERO_SVG
        + '</div>',
        unsafe_allow_html=True
    )

    # Carte "À propos du projet"
    st.markdown(
        '<div class="home-card">'
        '<div>' + svg(ICON_TARGET, 86) + '</div>'
        '<div class="hc-sep"></div>'
        '<div>'
        '<div class="hc-t">À propos du projet</div>'
        '<div class="hc-l">' + svg(ICON_USERS_DARK, 30)
        + '<span>Développé par :</span>'
        '<span class="hc-nom">Salma Hamdan &amp; Ferdaous Daoud</span></div>'
        '<div class="hc-l">' + svg(ICON_CALENDAR, 30)
        + '<span>Projet réalisé dans le cadre du mini-projet GSR1 – 2026.</span></div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    # Boutons cliquables
    st.markdown(
        '<div class="home-grid">'
        + bouton_accueil("plasma", ICON_PLASMA, "Mode Plasma")
        + bouton_accueil("satellite", ICON_SATELLITE, "Mode Satellite")
        + bouton_accueil("comparaison", ICON_CHART, "Comparaison")
        + '</div>',
        unsafe_allow_html=True
    )


# =====================================================
# MODE 1 : PLASMA
# =====================================================

elif page == PAGE_PLASMA:

    afficher_plasma()


# =====================================================
# MODE 2 : SATELLITE
# =====================================================

elif page == PAGE_SATELLITE:

    afficher_satellite()


# =====================================================
# COMPARAISON
# =====================================================

elif page == PAGE_COMPARAISON:

    afficher_comparaison()


# =====================================================
# À PROPOS
# =====================================================

elif page == PAGE_APROPOS:

    afficher_apropos()


# =====================================================
# PIED DE PAGE DE LA SIDEBAR (toujours en dernier)
# =====================================================

st.sidebar.divider()

st.sidebar.caption(NOM_APP)
st.sidebar.caption("Propagation électromagnétique | 2026")

st.sidebar.markdown(EARTH, unsafe_allow_html=True)