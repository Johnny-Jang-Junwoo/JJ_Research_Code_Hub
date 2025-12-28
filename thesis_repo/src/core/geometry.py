"""
===============================================================================
MODULE: geometry.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Status:         Planning

Purpose:
--------
Define the Sample class representing multi-layer thin film structures and
generate the spatial grid (z-axis) for optical and thermal simulations.

Classes:
--------
Sample :
    Represents a multi-layer stack with material properties, thicknesses,
    and interfaces. Provides methods to generate uniform or adaptive z-grids
    for finite-difference simulations.

Functions:
----------
generate_z_grid(layer_stack, dz) :
    Create a 1D spatial grid along the depth (z-axis) of the sample,
    accounting for layer boundaries and interface positions.

Notes:
------
The z-grid must be fine enough to resolve:
- Optical absorption depths (typically 10-100 nm)
- Thermal diffusion lengths (temperature-dependent)
- Interface thermal resistances (Kapitza resistance)

===============================================================================
"""
