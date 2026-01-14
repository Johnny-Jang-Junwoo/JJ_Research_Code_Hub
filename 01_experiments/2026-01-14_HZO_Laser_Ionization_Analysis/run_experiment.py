"""
===============================================================================
EXPERIMENT: HZO Laser Ionization Analysis
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2026-01-14
Last Modified:  2026-01-14
Thesis Section: Chapter X - Laser-Induced Phase Transitions
Status:         Complete

Purpose:
--------
Interactive analysis of laser-matter interactions for HZO (Hf0.5Zr0.5O2) thin
films. Calculates the Keldysh parameter and optical tunneling probability to
determine the dominant ionization mechanism (multiphoton vs. tunneling).

Physics Background:
-------------------
The Keldysh parameter (gamma) determines the ionization regime:

    gamma = omega * sqrt(2 * m* * E_g) / (e * E_field)

where:
    - omega = 2*pi*c/lambda is the laser angular frequency [rad/s]
    - m* = m_eff * m_e is the reduced effective mass [kg]
    - E_g is the bandgap energy [J]
    - e is the elementary charge [C]
    - E_field is the local electric field amplitude [V/m]

Regime classification:
    - gamma >> 1: Multiphoton ionization (MPI) - perturbative
    - gamma << 1: Tunneling ionization - non-perturbative
    - gamma ~ 1: Transition regime - mixed behavior

Tunneling probability follows the Keldysh/Zener formula:

    P_tunnel ~ exp( -4*sqrt(2*m*) * E_g^(3/2) / (3*e*hbar*E_field) )

This exponential suppression factor determines the likelihood of direct
band-to-band tunneling at a given field strength.

Expected Results:
-----------------
For HZO (E_g = 5.5 eV):
    - At I ~ 10^12 W/cm^2: gamma ~ 10 (multiphoton regime)
    - At I ~ 10^14 W/cm^2: gamma ~ 1 (transition regime)
    - At I > 10^15 W/cm^2: gamma < 0.5 (tunneling regime)

References:
-----------
[1] Keldysh, L.V. (1965). JETP 20(5), 1307-1314.
[2] Schaffer et al. (2001). Meas. Sci. Technol. 12, 1784.
===============================================================================
"""

import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(project_root))

import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
from typing import Dict, Tuple, Any

from src.core.logging_setup import get_logger, close_logger
from src.core.config import load_config
from src.core.metadata import MetadataTracker
from src.visualization.theme import apply_publication_style

# Initialize logger for this module
logger = get_logger(__name__, log_dir="logs")


# =============================================================================
# PHYSICAL CONSTANTS (loaded from config, with fallback values)
# =============================================================================
DEFAULT_CONSTANTS = {
    "h_bar": 1.0545718e-34,    # Reduced Planck constant [J*s]
    "c": 2.99792458e8,         # Speed of light [m/s]
    "eps_0": 8.8541878e-12,    # Vacuum permittivity [F/m]
    "e_charge": 1.6021766e-19, # Elementary charge [C]
    "m_e": 9.10938356e-31,     # Electron mass [kg]
}


def get_user_input(defaults: Dict[str, float]) -> Dict[str, float]:
    """
    Interactively prompt user for laser parameters via terminal.

    Physics:
    --------
    Peak intensity is calculated from pulse parameters assuming:
    - Gaussian temporal profile (FWHM duration)
    - Flat-top square spatial profile (uniform intensity over L x L)

        I_peak = E_pulse / (tau_pulse * L^2)  [W/cm^2]

    where L is the side length of the square beam and area is in cm^2
    for conventional intensity units.

    Parameters
    ----------
    defaults : dict
        Dictionary containing default values:
        - wavelength_nm : float, default wavelength [nm]
        - pulse_energy_uJ : float, default pulse energy [uJ]
        - pulse_duration_fs : float, default FWHM pulse duration [fs]
        - spot_side_um : float, default square side length [um]

    Returns
    -------
    params : dict
        Dictionary containing:
        - lambda_nm : float, wavelength [nm]
        - intensity_W_cm2 : float, peak intensity [W/cm^2]
        - duration_fs : float, pulse duration [fs]
        - energy_uJ : float, pulse energy [uJ]
        - spot_side_um : float, square beam side length [um]

    Example
    -------
    >>> defaults = {'wavelength_nm': 800, 'pulse_energy_uJ': 1.0,
    ...             'pulse_duration_fs': 100, 'spot_side_um': 20}
    >>> params = get_user_input(defaults)
    Enter Wavelength (nm) [default 800]: 515
    ...
    """
    logger.info("Starting interactive laser parameter input")

    try:
        # Wavelength
        wavelength_input = input(
            f"Enter Wavelength (nm) [default {defaults['wavelength_nm']}]: "
        )
        wavelength = float(wavelength_input) if wavelength_input else defaults['wavelength_nm']

        # Pulse energy
        energy_input = input(
            f"Enter Pulse Energy (uJ) [default {defaults['pulse_energy_uJ']}]: "
        )
        pulse_energy = float(energy_input) if energy_input else defaults['pulse_energy_uJ']

        # Pulse duration
        duration_input = input(
            f"Enter Pulse Duration (fs) [default {defaults['pulse_duration_fs']}]: "
        )
        pulse_duration = float(duration_input) if duration_input else defaults['pulse_duration_fs']

        # Square beam side length
        side_input = input(
            f"Enter Square Beam Side Length (um) [default {defaults['spot_side_um']}]: "
        )
        spot_side = float(side_input) if side_input else defaults['spot_side_um']

        # Calculate peak intensity for flat-top square beam
        # Area in cm^2: A = (L_um * 1e-4 cm/um)^2
        area_cm2 = (spot_side * 1e-4) ** 2  # [cm^2]

        # Power in W: P = E_uJ * 1e-6 J/uJ / (tau_fs * 1e-15 s/fs)
        peak_power_W = (pulse_energy * 1e-6) / (pulse_duration * 1e-15)  # [W]

        # Intensity: I = P / A (uniform for flat-top)
        intensity_W_cm2 = peak_power_W / area_cm2  # [W/cm^2]

        logger.info(f"User input - Wavelength: {wavelength} nm")
        logger.info(f"User input - Pulse energy: {pulse_energy} uJ")
        logger.info(f"User input - Pulse duration: {pulse_duration} fs")
        logger.info(f"User input - Square side length: {spot_side} um")
        logger.info(f"Calculated peak intensity: {intensity_W_cm2:.2e} W/cm^2")

        return {
            "lambda_nm": wavelength,
            "intensity_W_cm2": intensity_W_cm2,
            "duration_fs": pulse_duration,
            "energy_uJ": pulse_energy,
            "spot_side_um": spot_side,
        }

    except ValueError as e:
        logger.warning(f"Invalid input: {e}. Using default parameters.")
        # Calculate default intensity for flat-top square beam
        area_cm2 = (defaults['spot_side_um'] * 1e-4) ** 2
        peak_power_W = (defaults['pulse_energy_uJ'] * 1e-6) / (defaults['pulse_duration_fs'] * 1e-15)
        intensity_W_cm2 = peak_power_W / area_cm2

        return {
            "lambda_nm": defaults['wavelength_nm'],
            "intensity_W_cm2": intensity_W_cm2,
            "duration_fs": defaults['pulse_duration_fs'],
            "energy_uJ": defaults['pulse_energy_uJ'],
            "spot_side_um": defaults['spot_side_um'],
        }


def calculate_keldysh_parameter(
    wavelength_nm: float,
    intensity_W_cm2: float,
    bandgap_eV: float,
    effective_mass_ratio: float,
    refractive_index: float,
    constants: Dict[str, float]
) -> Tuple[float, float]:
    """
    Calculate the Keldysh parameter for given laser and material conditions.

    Physics:
    --------
    The Keldysh parameter gamma determines the ionization mechanism:

        gamma = omega * sqrt(2 * m* * E_g) / (e * E_field)

    where the local electric field inside the material is:

        E_field = sqrt(2 * I / (c * n * eps_0))  [V/m]

    The factor of 2 accounts for time-averaging of the oscillating field.

    Parameters
    ----------
    wavelength_nm : float
        Laser wavelength [nm]
    intensity_W_cm2 : float
        Peak laser intensity [W/cm^2]
    bandgap_eV : float
        Material bandgap energy [eV]
    effective_mass_ratio : float
        Reduced effective mass ratio m*/m_e [dimensionless]
    refractive_index : float
        Material refractive index at laser wavelength [dimensionless]
    constants : dict
        Physical constants dictionary

    Returns
    -------
    gamma : float
        Keldysh parameter [dimensionless]
    E_field : float
        Electric field amplitude inside material [V/m]

    Example
    -------
    >>> gamma, E = calculate_keldysh_parameter(
    ...     wavelength_nm=800, intensity_W_cm2=1e13,
    ...     bandgap_eV=5.5, effective_mass_ratio=0.75,
    ...     refractive_index=2.0, constants=DEFAULT_CONSTANTS)
    >>> print(f"gamma = {gamma:.2f}")
    gamma = 3.14
    """
    # Unpack constants
    h_bar = constants["h_bar"]     # [J*s]
    c = constants["c"]             # [m/s]
    eps_0 = constants["eps_0"]     # [F/m]
    e = constants["e_charge"]      # [C]
    m_e = constants["m_e"]         # [kg]

    # Convert units to SI
    wavelength_m = wavelength_nm * 1e-9           # [m]
    intensity_W_m2 = intensity_W_cm2 * 1e4        # [W/m^2]
    bandgap_J = bandgap_eV * e                    # [J]
    m_star = effective_mass_ratio * m_e          # [kg]

    # Angular frequency
    omega = 2 * np.pi * c / wavelength_m  # [rad/s]

    # Local electric field amplitude inside material
    # From I = (1/2) * n * eps_0 * c * E^2 (time-averaged Poynting vector)
    # E = sqrt(2 * I / (n * eps_0 * c))
    E_field = np.sqrt(2 * intensity_W_m2 / (refractive_index * eps_0 * c))  # [V/m]

    # Keldysh parameter
    # gamma = omega * sqrt(2 * m* * E_g) / (e * E)
    numerator = omega * np.sqrt(2 * m_star * bandgap_J)
    denominator = e * E_field
    gamma = numerator / denominator  # [dimensionless]

    logger.debug(f"omega = {omega:.3e} rad/s")
    logger.debug(f"E_field = {E_field:.3e} V/m")
    logger.debug(f"gamma = {gamma:.4f}")

    return gamma, E_field


def calculate_tunneling_probability(
    E_field: float,
    bandgap_eV: float,
    effective_mass_ratio: float,
    constants: Dict[str, float]
) -> float:
    """
    Calculate the tunneling probability exponential factor.

    Physics:
    --------
    The Keldysh/Zener tunneling probability follows:

        P_tunnel ~ exp( -E_critical / E_field )

    where the critical field is:

        E_critical = 4 * sqrt(2*m*) * E_g^(3/2) / (3 * e * hbar)

    This exponential suppression factor represents the WKB tunneling
    probability through the bandgap potential barrier.

    Parameters
    ----------
    E_field : float
        Electric field amplitude [V/m]
    bandgap_eV : float
        Material bandgap energy [eV]
    effective_mass_ratio : float
        Reduced effective mass ratio m*/m_e [dimensionless]
    constants : dict
        Physical constants dictionary

    Returns
    -------
    P_tunnel : float
        Tunneling probability factor exp(-E_crit/E) [dimensionless]
        Returns 0.0 if field is too weak (< 1 MV/m) to avoid overflow.

    Example
    -------
    >>> P = calculate_tunneling_probability(
    ...     E_field=1e10, bandgap_eV=5.5,
    ...     effective_mass_ratio=0.75, constants=DEFAULT_CONSTANTS)
    >>> print(f"P_tunnel ~ {P:.2e}")
    """
    # Unpack constants
    h_bar = constants["h_bar"]     # [J*s]
    e = constants["e_charge"]      # [C]
    m_e = constants["m_e"]         # [kg]

    # Convert to SI
    bandgap_J = bandgap_eV * e     # [J]
    m_star = effective_mass_ratio * m_e  # [kg]

    # Critical field for tunneling
    # E_crit = 4 * sqrt(2*m*) * E_g^(3/2) / (3 * e * hbar)
    E_crit_numerator = 4 * np.sqrt(2 * m_star) * (bandgap_J ** 1.5)
    E_crit_denominator = 3 * e * h_bar
    E_critical = E_crit_numerator / E_crit_denominator  # [V/m]

    # Avoid numerical overflow for weak fields
    if E_field < 1e6:  # < 1 MV/m
        logger.debug("Field too weak for significant tunneling")
        return 0.0

    # Tunneling exponent
    exponent = -E_critical / E_field

    # Probability factor
    P_tunnel = np.exp(exponent)

    logger.debug(f"E_critical = {E_critical:.3e} V/m")
    logger.debug(f"Tunneling exponent = {exponent:.2f}")
    logger.debug(f"P_tunnel = {P_tunnel:.3e}")

    return P_tunnel


def calculate_physics(
    params: Dict[str, float],
    material: Dict[str, Any],
    constants: Dict[str, float]
) -> Tuple[float, float, float]:
    """
    Calculate Keldysh parameter and tunneling probability from laser parameters.

    Physics:
    --------
    Combines Keldysh parameter calculation with tunneling probability:

        gamma = omega * sqrt(2 * m* * E_g) / (e * E_field)
        P_tunnel ~ exp( -4*sqrt(2*m*) * E_g^(3/2) / (3*e*hbar*E) )

    Parameters
    ----------
    params : dict
        Laser parameters containing:
        - lambda_nm : float, wavelength [nm]
        - intensity_W_cm2 : float, peak intensity [W/cm^2]
    material : dict
        Material properties containing:
        - bandgap_eV : float, bandgap [eV]
        - effective_mass_ratio : float, m*/m_e
        - refractive_index : float, n
    constants : dict
        Physical constants

    Returns
    -------
    gamma : float
        Keldysh parameter [dimensionless]
    P_tunnel : float
        Tunneling probability factor [dimensionless]
    E_field : float
        Electric field amplitude [V/m]
    """
    # Calculate Keldysh parameter
    gamma, E_field = calculate_keldysh_parameter(
        wavelength_nm=params["lambda_nm"],
        intensity_W_cm2=params["intensity_W_cm2"],
        bandgap_eV=material["bandgap_eV"],
        effective_mass_ratio=material["effective_mass_ratio"],
        refractive_index=material["refractive_index"],
        constants=constants
    )

    # Calculate tunneling probability
    P_tunnel = calculate_tunneling_probability(
        E_field=E_field,
        bandgap_eV=material["bandgap_eV"],
        effective_mass_ratio=material["effective_mass_ratio"],
        constants=constants
    )

    return gamma, P_tunnel, E_field


def classify_regime(gamma: float, thresholds: Dict[str, float]) -> str:
    """
    Classify ionization regime based on Keldysh parameter.

    Physics:
    --------
    The Keldysh parameter separates different ionization mechanisms:

        gamma >> 1: Multiphoton ionization (perturbative regime)
        gamma << 1: Tunneling ionization (strong-field regime)
        gamma ~ 1:  Transition regime (both mechanisms compete)

    Parameters
    ----------
    gamma : float
        Keldysh parameter [dimensionless]
    thresholds : dict
        Classification thresholds containing:
        - multiphoton_threshold : float, gamma above this is MPI
        - tunneling_threshold : float, gamma below this is tunneling

    Returns
    -------
    regime : str
        Classification string: "Multiphoton", "Tunneling", or "Transition/Mixed"
    """
    if gamma > thresholds["multiphoton_threshold"]:
        return "Multiphoton Ionization (MPI)"
    elif gamma < thresholds["tunneling_threshold"]:
        return "Tunneling Ionization"
    else:
        return "Transition/Mixed Regime"


def generate_theoretical_curves(
    wavelength_nm: float,
    intensity_range: Dict[str, float],
    material: Dict[str, Any],
    constants: Dict[str, float]
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Generate theoretical Keldysh and tunneling curves over intensity range.

    Parameters
    ----------
    wavelength_nm : float
        Laser wavelength [nm]
    intensity_range : dict
        Range specification containing:
        - min_W_cm2 : float, minimum intensity [W/cm^2]
        - max_W_cm2 : float, maximum intensity [W/cm^2]
        - n_points : int, number of points
    material : dict
        Material properties
    constants : dict
        Physical constants

    Returns
    -------
    intensities : ndarray
        Intensity array [W/cm^2]
    gammas : ndarray
        Keldysh parameter array [dimensionless]
    P_tunnels : ndarray
        Tunneling probability array [dimensionless]
    """
    # Ensure values are floats (YAML may load scientific notation as strings)
    I_min = float(intensity_range["min_W_cm2"])
    I_max = float(intensity_range["max_W_cm2"])
    n_pts = int(intensity_range["n_points"])

    intensities = np.logspace(np.log10(I_min), np.log10(I_max), n_pts)

    gammas = np.zeros_like(intensities)
    P_tunnels = np.zeros_like(intensities)

    for i, I in enumerate(intensities):
        temp_params = {"lambda_nm": wavelength_nm, "intensity_W_cm2": I}
        g, p, _ = calculate_physics(temp_params, material, constants)
        gammas[i] = g
        P_tunnels[i] = p

    logger.info(f"Generated theoretical curves with {len(intensities)} points")

    return intensities, gammas, P_tunnels


def plot_results(
    user_gamma: float,
    user_P_tunnel: float,
    user_params: Dict[str, float],
    intensities: np.ndarray,
    gammas: np.ndarray,
    P_tunnels: np.ndarray,
    material_name: str,
    plot_config: Dict[str, Any],
    experiment_dir: Path
) -> None:
    """
    Generate publication-quality dual-axis plot of ionization analysis.

    Creates a log-log plot showing:
    - Keldysh parameter vs. intensity (left axis, blue)
    - Tunneling probability vs. intensity (right axis, orange)
    - User's input point highlighted in red

    Parameters
    ----------
    user_gamma : float
        User's calculated Keldysh parameter
    user_P_tunnel : float
        User's calculated tunneling probability
    user_params : dict
        User's laser parameters
    intensities : ndarray
        Theoretical intensity array [W/cm^2]
    gammas : ndarray
        Theoretical Keldysh parameter array
    P_tunnels : ndarray
        Theoretical tunneling probability array
    material_name : str
        Material identifier for plot title
    plot_config : dict
        Plotting configuration
    experiment_dir : Path
        Directory to save figure
    """
    logger.info("Generating ionization analysis plot")

    # Apply publication style
    apply_publication_style(
        latex=plot_config.get("use_latex", False),
        style=plot_config.get("style", "thesis")
    )

    fig, ax1 = plt.subplots(figsize=plot_config.get("figure_size", [10, 6]))

    # === Left axis: Keldysh Parameter ===
    color_keldysh = '#0173B2'  # Blue
    ax1.set_xlabel(r'Intensity [W/cm$^2$]')
    ax1.set_ylabel(r'Keldysh Parameter $\gamma$', color=color_keldysh)
    ax1.loglog(
        intensities, gammas,
        color=color_keldysh, linewidth=2,
        label=r'$\gamma$ (Keldysh)'
    )
    ax1.tick_params(axis='y', labelcolor=color_keldysh)

    # Mark user's point
    ax1.scatter(
        user_params['intensity_W_cm2'], user_gamma,
        color='#D62728', s=150, zorder=5,
        marker='*', edgecolors='black', linewidth=1.5,
        label='Your Input'
    )

    # Reference lines for regime boundaries
    ax1.axhline(y=1.0, color='gray', linestyle='--', alpha=0.6, linewidth=1)
    y_text_pos = ax1.get_ylim()
    ax1.text(
        intensities[0] * 1.5, 1.3,
        r'Multiphoton ($\gamma > 1$)',
        color='gray', fontsize=10
    )
    ax1.text(
        intensities[0] * 1.5, 0.7,
        r'Tunneling ($\gamma < 1$)',
        color='gray', fontsize=10
    )

    # === Right axis: Tunneling Probability ===
    ax2 = ax1.twinx()
    color_tunnel = '#DE8F05'  # Orange
    ax2.set_ylabel(
        r'Tunneling Probability Factor $\exp(-E_c/E)$',
        color=color_tunnel
    )

    # Filter out zero probabilities for log plot
    valid_mask = P_tunnels > 0
    if np.any(valid_mask):
        ax2.loglog(
            intensities[valid_mask], P_tunnels[valid_mask],
            color=color_tunnel, linestyle='--', linewidth=2,
            label='Tunneling Prob.'
        )
    ax2.tick_params(axis='y', labelcolor=color_tunnel)

    # Title with date and user intensity
    title = (
        f"{material_name} Ionization Analysis | "
        f"{datetime.now().strftime('%Y-%m-%d')}\n"
        f"User Input: {user_params['intensity_W_cm2']:.2e} W/cm$^2$ | "
        f"$\\lambda$ = {user_params['lambda_nm']:.0f} nm"
    )
    plt.title(title)

    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right')

    fig.tight_layout()

    # Save figure
    if plot_config.get("save_figure", True):
        figures_dir = experiment_dir / "figures"
        figures_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        fig_format = plot_config.get("figure_format", "pdf")
        filename = f"keldysh_analysis_{timestamp}.{fig_format}"
        filepath = figures_dir / filename

        fig.savefig(filepath, dpi=plot_config.get("dpi", 300))
        logger.info(f"Figure saved to: {filepath}")

    plt.show()


def main():
    """
    Main experiment execution function.

    Workflow:
    1. Load configuration from config.yaml
    2. Initialize metadata tracking
    3. Prompt user for laser parameters
    4. Calculate Keldysh parameter and tunneling probability
    5. Generate theoretical curves
    6. Plot results with user's point highlighted
    7. Save metadata and close logging
    """
    # Get experiment directory
    experiment_dir = Path(__file__).resolve().parent

    # Session banner
    print("=" * 70)
    print(f"  HZO LASER IONIZATION ANALYSIS")
    print(f"  Session: Junwoo Jang | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    logger.info("=" * 50)
    logger.info("Starting HZO Laser Ionization Analysis")
    logger.info("=" * 50)

    # Load configuration
    config_path = experiment_dir / "config.yaml"
    config = load_config(config_path)
    logger.info(f"Configuration loaded from {config_path.name}")

    # Initialize metadata tracker
    tracker = MetadataTracker(experiment_dir=experiment_dir)
    tracker.start()

    # Extract configuration sections
    # Always use hardcoded physical constants (they don't change)
    constants = DEFAULT_CONSTANTS
    material = config["material"]
    laser_defaults = config["laser_defaults"]
    sim_config = config["simulation"]
    plot_config = config["plotting"]
    thresholds = config["classification"]

    # Log material properties
    logger.info(f"Material: {material['name']}")
    logger.info(f"  Bandgap: {material['bandgap_eV']} eV")
    logger.info(f"  Effective mass ratio: {material['effective_mass_ratio']}")
    logger.info(f"  Refractive index: {material['refractive_index']}")

    # Add material parameters to metadata
    tracker.add_parameter("material_name", material["name"])
    tracker.add_parameter("bandgap", material["bandgap_eV"], "eV")
    tracker.add_parameter("effective_mass_ratio", material["effective_mass_ratio"])
    tracker.add_parameter("refractive_index", material["refractive_index"])

    # Get user input
    print("\n--- LASER PARAMETER INPUT ---")
    user_params = get_user_input(laser_defaults)

    # Add laser parameters to metadata
    tracker.add_parameter("wavelength", user_params["lambda_nm"], "nm")
    tracker.add_parameter("pulse_energy", user_params["energy_uJ"], "uJ")
    tracker.add_parameter("pulse_duration", user_params["duration_fs"], "fs")
    tracker.add_parameter("spot_side_length", user_params["spot_side_um"], "um")
    tracker.add_parameter("peak_intensity", user_params["intensity_W_cm2"], "W/cm^2")

    print(f"\n-> Calculated Peak Intensity: {user_params['intensity_W_cm2']:.2e} W/cm^2")

    # Calculate physics for user's parameters
    user_gamma, user_P_tunnel, user_E_field = calculate_physics(
        user_params, material, constants
    )

    # Classify regime
    regime = classify_regime(user_gamma, thresholds)

    # Add results to metadata
    tracker.add_result("keldysh_parameter", user_gamma)
    tracker.add_result("tunneling_probability_factor", user_P_tunnel)
    tracker.add_result("electric_field", user_E_field, "V/m")
    tracker.add_result("ionization_regime", regime)

    # Generate theoretical curves
    intensities, gammas, P_tunnels = generate_theoretical_curves(
        wavelength_nm=user_params["lambda_nm"],
        intensity_range=sim_config["intensity_range"],
        material=material,
        constants=constants
    )

    # Generate plot
    plot_results(
        user_gamma=user_gamma,
        user_P_tunnel=user_P_tunnel,
        user_params=user_params,
        intensities=intensities,
        gammas=gammas,
        P_tunnels=P_tunnels,
        material_name=material["name"],
        plot_config=plot_config,
        experiment_dir=experiment_dir
    )

    # Print results summary
    print("\n" + "=" * 50)
    print("  RESULTS SUMMARY")
    print("=" * 50)
    print(f"  User Intensity:       {user_params['intensity_W_cm2']:.2e} W/cm^2")
    print(f"  Electric Field:       {user_E_field:.2e} V/m")
    print(f"  Keldysh Parameter:    {user_gamma:.4f}")
    print(f"  Tunneling Factor:     {user_P_tunnel:.3e}")
    print(f"  Ionization Regime:    {regime}")
    print("=" * 50)

    logger.info("Results Summary:")
    logger.info(f"  Keldysh parameter: {user_gamma:.4f}")
    logger.info(f"  Tunneling probability factor: {user_P_tunnel:.3e}")
    logger.info(f"  Ionization regime: {regime}")

    # Save metadata
    metadata_path = tracker.save()
    print(f"\nMetadata saved to: {metadata_path}")

    # Close logger
    close_logger(logger)

    print("\nExperiment complete.")


if __name__ == "__main__":
    main()
