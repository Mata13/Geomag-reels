"""Constantes físicas en SI (CODATA 2022)."""

SPEED_OF_LIGHT_m_per_s = 299_792_458.0  # exacta
ELEMENTARY_CHARGE_C = 1.602_176_634e-19  # exacta
PROTON_MASS_kg = 1.672_621_925_95e-27
JOULES_PER_MeV = ELEMENTARY_CHARGE_C * 1.0e6

# Especie -> (carga en C, masa en kg). Se añade una especie solo cuando un video la usa.
PARTICLES = {
    "proton": (ELEMENTARY_CHARGE_C, PROTON_MASS_kg),
}
