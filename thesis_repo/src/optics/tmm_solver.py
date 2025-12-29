"""
===============================================================================
MODULE: tmm_solver.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Last Modified:  2025-12-28
Thesis Section: Chapter 2 - Optical Theory
Status:         Complete

Purpose:
--------
Transfer Matrix Method (TMM) solver for calculating optical field distribution
and energy absorption in multi-layer thin films.

Physics Background:
-------------------
The Transfer Matrix Method solves Maxwell's equations for stratified media
by propagating electromagnetic fields through layers using 2x2 matrices.

For a single layer i with thickness d_i and complex refractive index n_i,
the phase thickness is:
    δ_i = (2π / λ) * n_i * d_i * cos(θ_i)

The interface matrix I_ij between layers i and j is:
    I_ij = (1/t_ij) * [[1, r_ij], [r_ij, 1]]
where r_ij and t_ij are Fresnel coefficients.

The propagation matrix P_i through layer i is:
    P_i = [[exp(-iδ_i), 0], [0, exp(iδ_i)]]

Heat generation rate Q(z) is derived from the electric field intensity:
    Q(z) = (1/2) * ω * ε_0 * Im(ε) * |E(z)|^2
         = (4π * n * k / λ) * (I(z))  [W/m^3]

Expected Results:
-----------------
- Reflectance (R) and Transmittance (T) of the stack
- Electric field distribution E(z) throughout the structure
- Volumetric heat generation Q(z) for thermal sourcing

Notes:
------
- Uses exp(-iωt) convention (forward wave is exp(ikz - iωt))
- Supports complex refractive indices (n + ik)
- Valid for coherent light source (lasers)

===============================================================================
"""

import numpy as np
from typing import List, Dict, Tuple, Union
from src.core.logging_setup import get_logger

# Initialize logger
logger = get_logger(__name__)


def solve_tmm(
    layer_stack: List[Dict[str, float]],
    wavelength: float,
    theta_inc: float = 0.0,
    polarization: str = 'p'
) -> Dict[str, Union[float, np.ndarray]]:
    """
    Solve for optical fields and properties of a multi-layer stack using TMM.

    Physics:
    --------
    Calculates the system transfer matrix M = I_01 * P_1 * I_12 * ... * I_(N-1)N
    to determine macroscopic R and T. Then reconstructs internal fields
    to find absorption profiles.

    Parameters
    ----------
    layer_stack : List[Dict]
        List of layers including semi-infinite substrate and ambient.
        Format: [{'n': 1.0, 'k': 0, 'd': 0}, {'n': 1.5, 'k': 0, 'd': 100e-9}, ...]
        Note: First and last layers are semi-infinite (d is ignored).
    wavelength : float
        Vacuum wavelength of incident light [m].
    theta_inc : float, optional
        Angle of incidence from the first medium [radians]. Default: 0.0.
    polarization : str, optional
        Polarization state: 's' (TE) or 'p' (TM). Default: 'p'.

    Returns
    -------
    results : Dict
        Dictionary containing:
        - 'R': Reflectance [0-1]
        - 'T': Transmittance [0-1]
        - 'A': Absorptance [0-1]
        - 'z_grid': Spatial grid points [m]
        - 'E_field_sq': Electric field intensity |E|^2 normalized to incident
        - 'Q': Volumetric heat generation [W/m^3] (assuming 1 W/m^2 input flux)

    Raises
    ------
    ValueError
        If wavelength <= 0 or polarization is invalid.
    """
    if wavelength <= 0:
        logger.error(f"Invalid wavelength: {wavelength}")
        raise ValueError("Wavelength must be positive")

    if polarization.lower() not in ['s', 'p']:
        logger.error(f"Invalid polarization: {polarization}")
        raise ValueError("Polarization must be 's' or 'p'")

    num_layers = len(layer_stack)
    logger.info(f"Solving TMM for {num_layers} layers at lambda={wavelength*1e9:.1f} nm, theta={np.degrees(theta_inc):.1f} deg")

    # 1. Extract properties and calculate complex indices
    n_list = np.array([L['n'] + 1j * L['k'] for L in layer_stack], dtype=np.complex128)
    d_list = np.array([L.get('d', 0.0) for L in layer_stack], dtype=np.float64)

    # 2. Calculate angles in all layers using Snell's Law (n0 sin0 = ni sini)
    # n0 * sin(theta0) is the conserved transverse momentum
    n0 = n_list[0]
    kz_list = (2 * np.pi / wavelength) * np.sqrt(n_list**2 - (n0 * np.sin(theta_inc))**2)

    # Cosines of angles in each layer (complex for absorbing media)
    cos_theta_list = kz_list / ((2 * np.pi / wavelength) * n_list)

    # 3. Calculate Interface Matrices (I_ij) and Propagation Matrices (P_i)
    # We store partial matrices to reconstruct fields later

    # M_tilde propagates fields from layer 0 to layer i
    M_list = [np.eye(2, dtype=np.complex128)]

    current_M = np.eye(2, dtype=np.complex128)

    for i in range(num_layers - 1):
        # Fresnel coefficients at interface i -> i+1
        n_i = n_list[i]
        n_j = n_list[i+1]
        cos_i = cos_theta_list[i]
        cos_j = cos_theta_list[i+1]

        if polarization == 's':
            num_r = n_i * cos_i - n_j * cos_j
            den_r = n_i * cos_i + n_j * cos_j
            r_ij = num_r / den_r
            t_ij = 2 * n_i * cos_i / den_r
        else: # 'p' polarization
            num_r = n_j * cos_i - n_i * cos_j
            den_r = n_j * cos_i + n_i * cos_j
            r_ij = num_r / den_r
            t_ij = 2 * n_i * cos_i / den_r

        # Interface matrix
        I_ij = (1 / t_ij) * np.array([[1, r_ij], [r_ij, 1]], dtype=np.complex128)

        # Update system matrix with interface
        current_M = np.dot(current_M, I_ij)

        # Propagation through layer i+1 (if not the final semi-infinite layer)
        if i < num_layers - 2:
            delta = kz_list[i+1] * d_list[i+1]
            P_j = np.array([
                [np.exp(-1j * delta), 0],
                [0, np.exp(1j * delta)]
            ], dtype=np.complex128)

            # Update system matrix with propagation
            current_M = np.dot(current_M, P_j)

        # Store the matrix that maps incident field to the start of layer i+1
        M_list.append(current_M)

    # 4. Calculate Reflection and Transmission coefficients
    # The total matrix M relates fields in layer 0 to layer N: [E0+, E0-].T = M * [EN+, 0].T
    # We assume no backward wave in the final layer (EN- = 0)
    M_total = current_M

    # Transmission coefficient t = E_N+ / E_0+
    t_coeff = 1 / M_total[0, 0]

    # Reflection coefficient r = E_0- / E_0+
    r_coeff = M_total[1, 0] / M_total[0, 0]

    # Reflectance and Transmittance
    R = np.abs(r_coeff)**2

    # Transmittance needs adjustment for refractive index and angle difference
    # T = |t|^2 * Re(n_sub * cos_sub) / Re(n_inc * cos_inc)
    n_final = n_list[-1]
    cos_final = cos_theta_list[-1]
    cos_inc = cos_theta_list[0]

    factor = np.real(n_final * cos_final) / np.real(n0 * cos_inc)
    T = np.abs(t_coeff)**2 * factor

    A = 1 - R - T

    logger.info(f"Optical Results: R={R:.4f}, T={T:.4f}, A={A:.4f}")

    # 5. Calculate Internal Electric Fields
    # We assume incident amplitude E0+ = 1
    E0_plus = 1.0
    E_N_plus = t_coeff * E0_plus

    # Generate spatial grid and field array
    # We define a high-resolution grid for plotting/thermal source

    z_points = []
    E_sq_points = []
    Q_points = []

    current_z = 0.0

    # Loop strictly through finite layers (exclude first and last semi-infinite)
    # Usually TMM stacks define d[0] and d[-1] as 0 or ignore them.
    # We will compute fields inside layers 1 to N-2.

    for i in range(1, num_layers - 1):
        # We know fields at the start of layer i via M_list[i]
        # [E0+, E0-]^T = M_i * [Ei+, Ei-]^T
        # Inverting: [Ei+, Ei-]^T = inv(M_i) * [E0+, E0-]^T
        # However, [E0+, E0-] = [1, r]

        inv_M = np.linalg.inv(M_list[i])
        E_vec_start = np.dot(inv_M, np.array([1, r_coeff]))

        Ei_plus = E_vec_start[0]
        Ei_minus = E_vec_start[1]

        # Discretize layer i
        d_i = d_list[i]
        kz_i = kz_list[i]
        n_real = np.real(n_list[i])
        k_kappa = np.imag(n_list[i])

        # Grid resolution: generally 1 nm or smaller for skin depth
        dz = 1e-9 # 1 nm step
        num_steps = int(np.ceil(d_i / dz))
        z_local = np.linspace(0, d_i, num_steps)

        # Field at distance z inside layer i
        # E(z) = E+ * exp(i kz z) + E- * exp(-i kz z)
        field_dist = Ei_plus * np.exp(1j * kz_i * z_local) + \
                     Ei_minus * np.exp(-1j * kz_i * z_local)

        E_sq = np.abs(field_dist)**2

        # Calculate Heat Generation Q(z) [W/m^3]
        Q_local = (4 * np.pi * n_real * k_kappa / (wavelength * np.real(n0))) * E_sq

        z_points.extend(current_z + z_local)
        E_sq_points.extend(E_sq)
        Q_points.extend(Q_local)

        current_z += d_i

    results = {
        'R': float(R),
        'T': float(T),
        'A': float(A),
        'z_grid': np.array(z_points),
        'E_field_sq': np.array(E_sq_points),
        'Q': np.array(Q_points)
    }

    return results


logger.info("tmm_solver module imported successfully")
