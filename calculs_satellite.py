import numpy as np

# =====================================================
# CONSTANTE PHYSIQUE
# =====================================================

C = 299792458  # Vitesse de la lumière (m/s)


# =====================================================
# 1. PERTES EN ESPACE LIBRE (FSPL)
# =====================================================

def calcul_fspl(distance_km, frequence_ghz):

    if distance_km <= 0 or frequence_ghz <= 0:
        raise ValueError("La distance et la fréquence doivent être positives.")

    # Formule FSPL en dB
    fspl = (
        92.45
        + 20 * np.log10(distance_km)
        + 20 * np.log10(frequence_ghz)
    )

    return fspl


# =====================================================
# 2. PERTES TOTALES
# =====================================================

def calcul_pertes_totales(
    distance_km,
    frequence_ghz,
    pertes_atmospheriques=0
):

    fspl = calcul_fspl(
        distance_km,
        frequence_ghz
    )

    pertes_totales = fspl + pertes_atmospheriques

    return fspl, pertes_totales


# =====================================================
# 3. RETARD DE PROPAGATION
# =====================================================

def calcul_retard(distance_km):

    distance_m = distance_km * 1000

    retard_s = distance_m / C

    retard_ms = retard_s * 1000

    return retard_ms


# =====================================================
# 4. RETARD ALLER-RETOUR
# =====================================================

def calcul_rtt(distance_km):

    retard_ms = calcul_retard(distance_km)

    return 2 * retard_ms