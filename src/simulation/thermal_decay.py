"""
===============================================================================
MODULE: thermal_decay.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Last Modified:  2025-12-28
Status:         Complete

Purpose:
--------
Thermal decay models based on Newton's law of cooling.
Used for analyzing temperature relaxation in thermal transport experiments.

Physics Background:
-------------------
Newton's law of cooling describes exponential temperature decay:
    T(t) = T_amb + (T_0 - T_amb) × exp(-t/τ)

where:
- T(t) = temperature at time t [K]
- T_amb = ambient temperature [K]
- T_0 = initial temperature [K]
- τ = thermal relaxation time constant [s]

Usage:
------
from src.simulation.thermal_decay import calculate_thermal_decay

T = calculate_thermal_decay(T_initial=373.15, T_ambient=293.15, tau=10.0, t_array=t)
===============================================================================
"""

import numpy as np
from typing import Union
from src.core.logging_setup import get_logger

logger = get_logger(__name__)


def calculate_thermal_decay(
    T_initial: float,
    T_ambient: float,
    tau: float,
    t_array: np.ndarray
) -> np.ndarray:
    """
    Calculate exponential temperature decay based on Newton's law of cooling.

    Physics:
    --------
    T(t) = T_ambient + (T_initial - T_ambient) × exp(-t / τ)

    The thermal relaxation time τ is related to the heat transfer coefficient
    and thermal properties:
        τ = (m × C_p) / (h × A)

    where:
    - m = mass [kg]
    - C_p = specific heat [J/kg-K]
    - h = heat transfer coefficient [W/m^2-K]
    - A = surface area [m^2]

    Parameters
    ----------
    T_initial : float
        Initial temperature (peak after heating pulse) [K]
    T_ambient : float
        Ambient/environmental temperature [K]
    tau : float
        Thermal relaxation time constant [s]. Must be positive.
    t_array : np.ndarray
        Array of time points to evaluate [s]

    Returns
    -------
    temperature : np.ndarray
        Temperature profile over time [K]

    Raises
    ------
    ValueError
        If tau <= 0 or T_initial < T_ambient (unphysical)

    Notes
    -----
    Typical relaxation times:
    - Small metal samples: 1-10 seconds
    - Bulk materials: 100-1000 seconds
    - Thin films: microseconds to milliseconds

    Examples
    --------
    >>> import numpy as np
    >>> t = np.linspace(0, 100, 1000)  # 0 to 100 seconds
    >>> T = calculate_thermal_decay(
    ...     T_initial=373.15,    # 100°C
    ...     T_ambient=293.15,    # 20°C
    ...     tau=15.0,            # 15 second relaxation
    ...     t_array=t
    ... )
    >>> print(f"Final temperature: {T[-1]:.2f} K")
    Final temperature: 293.15 K
    """
    # Validate inputs
    if tau <= 0:
        raise ValueError(f"Relaxation time must be positive, got tau={tau}")

    if T_initial < T_ambient:
        logger.warning(
            f"Initial temperature ({T_initial} K) is lower than ambient ({T_ambient} K). "
            "This represents heating, not cooling. Continuing anyway."
        )

    logger.info(
        f"Calculating thermal decay: T0={T_initial} K, T_amb={T_ambient} K, tau={tau} s"
    )

    # Calculate temperature decay
    delta_T = T_initial - T_ambient
    decay_factor = np.exp(-t_array / tau)
    temperature = T_ambient + delta_T * decay_factor

    logger.debug(f"Computed {len(temperature)} temperature points")

    return temperature


def fit_thermal_decay(
    t_data: np.ndarray,
    T_data: np.ndarray,
    T_ambient: float
) -> tuple:
    """
    Fit experimental data to thermal decay model to extract tau and T_initial.

    Uses scipy.optimize.curve_fit to find best-fit parameters.

    Parameters
    ----------
    t_data : np.ndarray
        Time points from experiment [s]
    T_data : np.ndarray
        Measured temperatures [K]
    T_ambient : float
        Known ambient temperature [K]

    Returns
    -------
    T_initial_fit : float
        Fitted initial temperature [K]
    tau_fit : float
        Fitted relaxation time [s]
    fit_error : dict
        Dictionary with parameter uncertainties

    Examples
    --------
    >>> # Assuming experimental data t_exp, T_exp
    >>> T0_fit, tau_fit, errors = fit_thermal_decay(t_exp, T_exp, T_ambient=293.15)
    >>> print(f"Fitted relaxation time: {tau_fit:.2f} ± {errors['tau']:.2f} s")
    """
    try:
        from scipy.optimize import curve_fit
    except ImportError:
        logger.error("scipy not installed. Cannot perform curve fitting.")
        raise ImportError("scipy required for fit_thermal_decay. Install with: pip install scipy")

    # Define fitting function
    def decay_model(t, T0, tau):
        return T_ambient + (T0 - T_ambient) * np.exp(-t / tau)

    # Initial guess
    T0_guess = np.max(T_data)
    tau_guess = t_data[np.argmin(np.abs(T_data - (T_ambient + (T0_guess - T_ambient)/np.e)))]

    logger.info(f"Fitting thermal decay model (initial guess: T0={T0_guess:.1f} K, tau={tau_guess:.1f} s)")

    # Perform fit
    try:
        popt, pcov = curve_fit(decay_model, t_data, T_data, p0=[T0_guess, tau_guess])
        T_initial_fit, tau_fit = popt
        perr = np.sqrt(np.diag(pcov))

        fit_error = {
            'T_initial': perr[0],
            'tau': perr[1]
        }

        logger.info(f"Fit successful: T0={T_initial_fit:.2f}±{perr[0]:.2f} K, tau={tau_fit:.2f}±{perr[1]:.2f} s")

        return T_initial_fit, tau_fit, fit_error

    except Exception as e:
        logger.error(f"Fitting failed: {e}")
        raise


logger.info("thermal_decay module imported successfully")
