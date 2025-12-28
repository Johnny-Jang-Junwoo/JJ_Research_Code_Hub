"""
===============================================================================
MODULE: tmm_solver.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Status:         Planning

Purpose:
--------
Transfer Matrix Method (TMM) solver for calculating optical field distribution
and energy absorption in multi-layer thin films.

Physics Background:
-------------------
The Transfer Matrix Method solves Maxwell's equations for stratified media
by propagating electromagnetic fields through layers using 2x2 matrices:

    E_out = M_total × E_in

where M_total is the product of:
- Interface matrices (Fresnel coefficients)
- Propagation matrices (phase accumulation)

From the electric field E(z), we calculate:
- Electric field intensity: I(z) = |E(z)|²
- Heat generation rate: Q(z) = (1/2) × ω × ε₀ × n × k × |E(z)|² [W/m³]

Functions:
----------
calculate_transfer_matrix(n, k, d, wavelength, theta) :
    Compute the transfer matrix for a single layer.

solve_tmm(layer_stack, wavelength, theta_inc) :
    Solve for electric field distribution E(z) across all layers.

calculate_field_intensity(E_field) :
    Compute |E(z)|² from complex electric field.

calculate_heat_generation(E_field, n, k, wavelength) :
    Convert electric field intensity to volumetric heat generation [W/m³].

calculate_reflectance_transmittance(M_total) :
    Extract R and T from total transfer matrix.

Notes:
------
- Valid for coherent light (laser pulses)
- Assumes plane wave illumination
- Neglects thermal effects on optical properties (valid for short pulses)
- Heat generation Q(z) is the source term for thermal diffusion equation

References:
-----------
[1] Macleod, H. A. "Thin-Film Optical Filters", 4th ed.
[2] Pettersson et al., J. Appl. Phys. 86, 487 (1999)

===============================================================================
"""
