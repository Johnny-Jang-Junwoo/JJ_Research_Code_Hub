"""
===============================================================================
EXPERIMENT: Copper Thermal Decay Demonstration
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-01-15
Last Modified:  2025-12-28
Thesis Section: Chapter 3 - Thermal Characterization Methods
Status:         Complete

Purpose:
--------
Demonstrate the complete experimental pipeline from configuration loading
to publication-ready figure generation. This example simulates thermal decay
of a copper sample using Newton's law of cooling.

Physics Background:
-------------------
Newton's law of cooling describes exponential temperature decay:
    T(t) = T_amb + (T_0 - T_amb) × exp(-t/τ)

where:
- T(t) = temperature at time t [K]
- T_amb = ambient temperature [K]
- T_0 = initial temperature [K]
- τ = thermal relaxation time constant [s]

For a copper sample cooling in air, the relaxation time depends on:
    τ = (m × C_p) / (h × A)
where h is the heat transfer coefficient and A is the surface area.

Expected Results:
-----------------
- Temperature decay curve from 373.15 K (100°C) to 293.15 K (20°C)
- Exponential fit showing τ ≈ 15 seconds
- Publication-quality figure with LaTeX labels
- Complete metadata file documenting all parameters

Notes:
------
This is a synthetic example for demonstration purposes. Real experiments
would load data from instruments rather than using analytical solutions.

===============================================================================
"""

import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import sys

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parents[2]))

from src.core.logging_setup import get_logger
from src.core.config import load_config
from src.core.metadata import MetadataTracker
from src.core.units import ThermalUnits
from src.simulation.thermal_decay import calculate_thermal_decay
from src.simulation.material_properties import get_material
from src.visualization.theme import apply_publication_style

# Initialize logging
logger = get_logger(__name__, log_dir="logs")
logger.info("=" * 80)
logger.info("STARTING THERMAL DECAY DEMONSTRATION EXPERIMENT")
logger.info("=" * 80)

# Initialize utilities
units = ThermalUnits()
tracker = MetadataTracker(experiment_dir=".")
tracker.start()


def main():
    """
    Main experiment execution.

    Physics:
    --------
    Simulates thermal decay of copper sample from initial temperature T_0
    to ambient temperature T_amb following Newton's law of cooling.

    Returns
    -------
    results : dict
        Dictionary containing simulation results with units
    """
    # Step 1: Load configuration
    logger.info("Loading configuration...")
    config = load_config("config.yaml")

    # Extract parameters
    material_name = config['simulation']['material']['name']
    T_initial = config['simulation']['temperature']['initial']
    T_ambient = config['simulation']['temperature']['ambient']
    duration = config['simulation']['time']['duration']
    timestep = config['simulation']['time']['timestep']
    tau = config['simulation']['decay']['tau']

    logger.info(f"Material: {material_name}")
    logger.info(f"Initial temperature: {T_initial} K ({units.kelvin_to_celsius(T_initial):.1f} °C)")
    logger.info(f"Ambient temperature: {T_ambient} K ({units.kelvin_to_celsius(T_ambient):.1f} °C)")
    logger.info(f"Relaxation time: {tau} s")

    # Step 2: Get material properties
    logger.info("Retrieving material properties...")
    material = get_material(material_name, temperature=300)

    # Record parameters in metadata
    tracker.add_parameter("material", material_name)
    tracker.add_parameter("T_initial", T_initial, "K")
    tracker.add_parameter("T_ambient", T_ambient, "K")
    tracker.add_parameter("tau", tau, "s")
    tracker.add_parameter("thermal_conductivity", material['k'], "W/m-K")
    tracker.add_parameter("density", material['rho'], "kg/m^3")
    tracker.add_parameter("specific_heat", material['Cp'], "J/kg-K")
    tracker.add_parameter("thermal_diffusivity", material['alpha'], "m^2/s")

    # Step 3: Create time array
    logger.info("Setting up time domain...")
    t = np.arange(0, duration + timestep, timestep)
    logger.info(f"Time points: {len(t)} (0 to {duration} s, step {timestep} s)")

    # Step 4: Calculate thermal decay
    logger.info("Calculating thermal decay...")
    temperature = calculate_thermal_decay(
        T_initial=T_initial,
        T_ambient=T_ambient,
        tau=tau,
        t_array=t
    )

    # Validate results
    final_temp = temperature[-1]
    logger.info(f"Final temperature: {final_temp:.2f} K ({units.kelvin_to_celsius(final_temp):.1f} °C)")

    # Check that temperature approaches ambient
    temp_diff = abs(final_temp - T_ambient)
    if temp_diff < 0.1:
        logger.info("✓ Temperature correctly approaches ambient")
    else:
        logger.warning(f"Temperature difference from ambient: {temp_diff:.2f} K")

    # Record results
    tracker.add_result("final_temperature", final_temp, "K")
    tracker.add_result("temperature_drop", T_initial - final_temp, "K")
    tracker.add_result("time_to_half", tau * np.log(2), "s")

    # Step 5: Create publication-quality plot
    logger.info("Generating publication-quality figure...")
    apply_publication_style(
        latex=config['plotting']['latex'],
        style=config['plotting']['style']
    )

    fig, ax = plt.subplots(figsize=(8, 5))

    # Plot temperature decay
    ax.plot(t, temperature, 'b-', linewidth=2, label='Simulation')

    # Add exponential fit overlay
    T_fit = calculate_thermal_decay(T_initial, T_ambient, tau, t)
    ax.plot(t, T_fit, 'r--', linewidth=1.5, alpha=0.7,
            label=f'Theory (tau={tau:.1f} s)')

    # Mark characteristic time (when T drops to 1/e of initial difference)
    t_char = tau
    T_char = T_ambient + (T_initial - T_ambient) / np.e
    ax.plot(t_char, T_char, 'ro', markersize=8,
            label=f't = tau ({t_char:.1f} s)')
    ax.axhline(T_char, color='gray', linestyle=':', alpha=0.5)
    ax.axvline(t_char, color='gray', linestyle=':', alpha=0.5)

    # Labels and formatting
    if config['plotting']['latex']:
        ax.set_xlabel(r'Time $t$ [s]', fontsize=14)
        ax.set_ylabel(r'Temperature $T$ [K]', fontsize=14)
        ax.set_title(r'Thermal Decay: Newton\'s Law of Cooling', fontsize=16)
    else:
        ax.set_xlabel('Time t [s]', fontsize=14)
        ax.set_ylabel('Temperature T [K]', fontsize=14)
        ax.set_title('Thermal Decay: Newton\'s Law of Cooling', fontsize=16)

    ax.legend(loc='upper right', framealpha=0.9)
    ax.grid(True, alpha=0.3)

    # Add text annotation with parameters
    textstr = (
        f'Material: {material_name.capitalize()}\n'
        f'T_0 = {T_initial:.1f} K\n'
        f'T_amb = {T_ambient:.1f} K\n'
        f'tau = {tau:.1f} s'
    )
    ax.text(0.05, 0.95, textstr, transform=ax.transAxes,
            fontsize=10, verticalalignment='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    plt.tight_layout()

    # Save figure
    if config['output']['save_figures']:
        figures_dir = Path("figures")
        figures_dir.mkdir(exist_ok=True)

        for fmt in config['plotting']['save_formats']:
            filepath = figures_dir / f"thermal_decay.{fmt}"
            plt.savefig(filepath, dpi=config['plotting']['dpi'], bbox_inches='tight')
            logger.info(f"Figure saved: {filepath}")

    logger.info("✓ Figure generation complete")

    # Step 6: Save data
    if config['output']['save_data']:
        data_dir = Path("data")
        data_dir.mkdir(exist_ok=True)

        data_file = data_dir / "thermal_decay_data.txt"
        np.savetxt(
            data_file,
            np.column_stack([t, temperature]),
            header="Time [s]\tTemperature [K]",
            fmt='%.6f'
        )
        logger.info(f"Data saved: {data_file}")

    # Prepare results dictionary
    results = {
        "time": t,
        "temperature": temperature,
        "material": material,
        "final_temperature": final_temp,
        "config": config
    }

    return results


if __name__ == "__main__":
    try:
        # Run experiment
        results = main()

        # Save metadata
        logger.info("Saving metadata...")
        metadata_file = tracker.save()
        logger.info(f"✓ Metadata saved: {metadata_file}")

        logger.info("=" * 80)
        logger.info("EXPERIMENT COMPLETED SUCCESSFULLY")
        logger.info("=" * 80)

        logger.info("\nGenerated outputs:")
        logger.info("  - figures/thermal_decay.pdf")
        logger.info("  - figures/thermal_decay.png")
        logger.info("  - data/thermal_decay_data.txt")
        logger.info(f"  - {metadata_file}")

        print("\n" + "="*80)
        print("EXPERIMENT COMPLETE!")
        print("="*80)
        print(f"Final temperature: {results['final_temperature']:.2f} K")
        print(f"Check the 'figures' directory for publication-ready plots")
        print(f"Check the 'metadata' directory for complete experiment record")
        print("="*80)

    except Exception as e:
        logger.error(f"Experiment failed: {e}", exc_info=True)
        raise
