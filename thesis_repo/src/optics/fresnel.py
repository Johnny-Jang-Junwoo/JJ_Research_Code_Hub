"""
===============================================================================
MODULE: fresnel.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Status:         Planning

Purpose:
--------
Fresnel equations solver for reflection and transmission coefficients at
interfaces between materials with complex refractive indices.

Physics Background:
-------------------
At an interface between two media with refractive indices n₁ and n₂,
the Fresnel coefficients determine the amplitude of reflected and
transmitted electromagnetic waves:

For s-polarization (TE):
    r_s = (n₁cosθ₁ - n₂cosθ₂) / (n₁cosθ₁ + n₂cosθ₂)
    t_s = 2n₁cosθ₁ / (n₁cosθ₁ + n₂cosθ₂)

For p-polarization (TM):
    r_p = (n₂cosθ₁ - n₁cosθ₂) / (n₂cosθ₁ + n₁cosθ₂)
    t_p = 2n₁cosθ₁ / (n₂cosθ₁ + n₁cosθ₂)

where θ₂ is determined by Snell's law: n₁sinθ₁ = n₂sinθ₂

Functions:
----------
fresnel_coefficients(n1, n2, theta1, polarization) :
    Calculate reflection (r) and transmission (t) coefficients.

fresnel_reflectance(n1, n2, theta1, polarization) :
    Calculate reflectance R = |r|².

fresnel_transmittance(n1, n2, theta1, polarization) :
    Calculate transmittance T accounting for oblique incidence.

snell_law(n1, n2, theta1) :
    Calculate refraction angle θ₂ from Snell's law.

brewster_angle(n1, n2) :
    Calculate Brewster's angle for p-polarization (zero reflection).

critical_angle(n1, n2) :
    Calculate critical angle for total internal reflection.

Notes:
------
- All angles in radians
- Refractive indices can be complex (n + ik) for absorbing materials
- Polarization: 's' (TE) or 'p' (TM)
- Energy conservation: R + T = 1 for non-absorbing media

===============================================================================
"""
