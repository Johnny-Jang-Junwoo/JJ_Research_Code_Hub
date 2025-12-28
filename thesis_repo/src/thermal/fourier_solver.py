"""
===============================================================================
MODULE: fourier_solver.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Status:         Planning

Purpose:
--------
Classical Fourier heat diffusion solver for single-temperature thermal
transport in non-metallic materials (dielectrics, semiconductors).

Physics Background:
-------------------
The Fourier heat equation describes thermal diffusion in materials where
electrons and phonons equilibrate instantaneously:

    ρ × C_p × ∂T/∂t = ∇·(κ ∇T) + Q(z,t)

or equivalently:
    ∂T/∂t = α × ∇²T + Q(z,t)/(ρ × C_p)

where:
- T = Temperature [K]
- ρ = Density [kg/m³]
- C_p = Specific heat [J/kg-K]
- κ = Thermal conductivity [W/m-K]
- α = Thermal diffusivity = κ/(ρ × C_p) [m²/s]
- Q(z,t) = Heat source from optical absorption [W/m³]

Classes:
--------
FourierSolver :
    Explicit finite-difference solver for 1D heat equation.

Functions:
----------
solve_heat_equation_1d(z_grid, t_grid, Q_source, thermal_props, T_initial) :
    Solve 1D transient heat equation with source term.

calculate_thermal_diffusivity(kappa, rho, Cp) :
    Compute α = κ/(ρ × C_p).

check_stability(dt, dz, alpha) :
    Verify Fourier number Fo = α×dt/dz² ≤ 0.5 for explicit method.

apply_boundary_conditions(T, BC_left, BC_right) :
    Apply boundary conditions at sample surfaces.

calculate_heat_flux(T, z_grid, kappa) :
    Compute heat flux q = -κ ∂T/∂z [W/m²].

Numerical Method:
-----------------
Explicit Forward-Time Central-Space (FTCS):
    T[i,n+1] = T[i,n] + Fo × (T[i+1,n] - 2×T[i,n] + T[i-1,n]) + Q[i,n]×dt/(ρ×Cp)

Stability Criterion:
    Fourier number: Fo = α×dt/dz² ≤ 0.5

Notes:
------
- Valid for dielectrics (SiO₂, Al₂O₃) and semiconductors (Si, GaAs)
- Assumes constant thermal properties (extension: T-dependent properties)
- Q(z,t) obtained from TMM solver (optical absorption)
- Boundary conditions: Adiabatic, isothermal, or convective

References:
-----------
[1] Incropera & DeWitt, "Fundamentals of Heat Transfer", 7th ed.
[2] Carslaw & Jaeger, "Conduction of Heat in Solids", 2nd ed.

===============================================================================
"""
