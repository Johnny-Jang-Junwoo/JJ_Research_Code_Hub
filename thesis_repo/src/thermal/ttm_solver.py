"""
===============================================================================
MODULE: ttm_solver.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Status:         Planning

Purpose:
--------
Two-Temperature Model (TTM) solver for ultrafast laser-material interactions
in metals where electrons and phonons have distinct temperatures.

Physics Background:
-------------------
The Two-Temperature Model describes energy transfer between electrons and
lattice (phonons) following ultrafast laser excitation:

Electron heat equation:
    C_e(T_e) ∂T_e/∂t = ∇·(κ_e ∇T_e) - G(T_e - T_p) + Q(z,t)

Phonon heat equation:
    C_p ∂T_p/∂t = ∇·(κ_p ∇T_p) + G(T_e - T_p)

where:
- T_e = Electron temperature [K]
- T_p = Phonon (lattice) temperature [K]
- C_e = Electron heat capacity [J/m³-K] (linear in T_e)
- C_p = Phonon heat capacity [J/m³-K]
- κ_e = Electron thermal conductivity [W/m-K]
- κ_p = Phonon thermal conductivity [W/m-K]
- G = Electron-phonon coupling constant [W/m³-K]
- Q(z,t) = Heat source from optical absorption [W/m³]

Classes:
--------
TTMSolver :
    Finite-difference solver for coupled TTM equations.

Functions:
----------
solve_ttm(z_grid, t_grid, Q_source, material_props, T_initial) :
    Solve coupled electron-phonon heat equations.

calculate_electron_heat_capacity(T_e, gamma) :
    C_e = γ × T_e where γ is material constant [J/m³-K²].

calculate_electron_thermal_conductivity(T_e, T_p, kappa_0) :
    Temperature-dependent electron thermal conductivity.

apply_boundary_conditions(T_e, T_p, BC_type) :
    Apply thermal boundary conditions (Dirichlet, Neumann, Robin).

Numerical Method:
-----------------
- Spatial discretization: Finite differences (2nd order central)
- Temporal discretization: Explicit forward Euler or implicit Crank-Nicolson
- Stability: CFL condition must be satisfied for explicit methods

Notes:
------
- Valid for metals (Au, Al, Cu) under femtosecond laser irradiation
- Timescale: Electron-phonon equilibration ~1-10 ps
- Assumes T_e >> T_Fermi initially, then relaxes
- Q(z,t) obtained from TMM solver (optical absorption)

References:
-----------
[1] Anisimov et al., Sov. Phys. JETP 39, 375 (1974)
[2] Qiu & Tien, J. Heat Transfer 115, 835 (1993)

===============================================================================
"""
