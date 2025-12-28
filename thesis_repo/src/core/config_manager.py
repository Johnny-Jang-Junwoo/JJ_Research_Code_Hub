"""
===============================================================================
MODULE: config_manager.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Status:         Planning

Purpose:
--------
Handle simulation configuration parameters for optical and thermal physics.

Provides a centralized interface for loading, validating, and accessing
simulation parameters from YAML/JSON configuration files.

Classes:
--------
SimulationConfig :
    Container for all simulation parameters including:
    - Laser parameters (wavelength, fluence, pulse duration)
    - Sample geometry (layer materials, thicknesses)
    - Optical simulation settings (z-grid resolution, boundary conditions)
    - Thermal simulation settings (time step, total duration, T_initial)
    - Output settings (save frequency, output directory)

Functions:
----------
load_config(filepath) :
    Load simulation configuration from YAML or JSON file.

validate_config(config) :
    Check that all required parameters are present and physically valid.

save_config(config, filepath) :
    Save current configuration to file for reproducibility.

Example Config Structure:
--------------------------
laser:
  wavelength: 800          # [nm]
  fluence: 10.0            # [mJ/cm^2]
  pulse_duration: 100e-15  # [s] (100 fs)

sample:
  layers:
    - material: "Gold"
      thickness: 100e-9    # [m]
    - material: "Silicon"
      thickness: 500e-9    # [m]

optics:
  z_resolution: 1e-9       # [m] Grid spacing

thermal:
  dt: 1e-15                # [s] Time step
  t_max: 1e-9              # [s] Total simulation time
  T_initial: 300           # [K] Initial temperature

===============================================================================
"""
