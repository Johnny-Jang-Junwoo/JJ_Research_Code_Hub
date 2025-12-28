"""
===============================================================================
SCRIPT: setup_project_structure.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Status:         Complete

Purpose:
--------
Initialize the directory structure for a Master's Thesis research repository
integrating Optical and Thermal physics simulations.

This script creates:
- Directory structure for materials database, experiments, documentation, and source code
- Python package structure with __init__.py files
- Placeholder files with docstrings for future implementation
- Configuration files (requirements.txt, .gitignore, README.md)

Usage:
------
python setup_project_structure.py

===============================================================================
"""

import os
from pathlib import Path


def create_directory_structure():
    """
    Create the complete directory structure for the thesis repository.

    Returns
    -------
    base_path : Path
        Root directory of the created structure
    """
    # Define base path (current directory)
    base_path = Path.cwd() / "thesis_repo"

    # Define directory structure
    directories = [
        "00_materials_db",
        "01_experiments",
        "docs",
        "src",
        "src/core",
        "src/optics",
        "src/thermal",
    ]

    print("="*80)
    print("CREATING THESIS REPOSITORY STRUCTURE")
    print("="*80)
    print(f"\nBase directory: {base_path}\n")

    # Create all directories
    for directory in directories:
        dir_path = base_path / directory
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"[OK] Created directory: {directory}/")

    return base_path


def create_init_files(base_path):
    """
    Create __init__.py files in all src/ subdirectories to make them Python packages.

    Parameters
    ----------
    base_path : Path
        Root directory of the project
    """
    print("\n" + "="*80)
    print("CREATING PYTHON PACKAGE FILES (__init__.py)")
    print("="*80 + "\n")

    init_files = [
        "src/__init__.py",
        "src/core/__init__.py",
        "src/optics/__init__.py",
        "src/thermal/__init__.py",
    ]

    for init_file in init_files:
        file_path = base_path / init_file
        with open(file_path, 'w', encoding='utf-8') as f:
            module_name = init_file.replace('/__init__.py', '').replace('/', '.')
            f.write(f'"""\n{module_name} package initialization.\n"""\n')
        print(f"[OK] Created: {init_file}")


def create_core_files(base_path):
    """
    Create core utility files with docstrings.

    Parameters
    ----------
    base_path : Path
        Root directory of the project
    """
    print("\n" + "="*80)
    print("CREATING CORE UTILITY FILES")
    print("="*80 + "\n")

    # geometry.py
    geometry_content = '''"""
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
'''

    # loader.py
    loader_content = '''"""
===============================================================================
MODULE: loader.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Status:         Planning

Purpose:
--------
Load material properties database from materials.json file.

The database contains optical (n, k) and thermal (Cp, rho, kappa) properties
for common materials used in optical-thermal simulations.

Functions:
----------
load_materials_database(filepath) :
    Load materials.json and return a dictionary of material properties.

get_material(material_name, wavelength, temperature) :
    Retrieve optical and thermal properties for a specific material at
    given wavelength [nm] and temperature [K].

validate_materials_database(database) :
    Verify that all required properties are present and physically valid.

Database Format:
----------------
{
    "material_name": {
        "optical": {
            "wavelength": [400, 500, 600, ...],  # [nm]
            "n": [3.5, 3.4, 3.3, ...],           # Refractive index (real)
            "k": [0.1, 0.2, 0.3, ...]            # Extinction coefficient
        },
        "thermal": {
            "Cp": 385,      # Specific heat [J/kg-K]
            "rho": 8960,    # Density [kg/m^3]
            "kappa": 401    # Thermal conductivity [W/m-K]
        }
    }
}

===============================================================================
"""
'''

    # config_manager.py
    config_content = '''"""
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
'''

    files = {
        "src/core/geometry.py": geometry_content,
        "src/core/loader.py": loader_content,
        "src/core/config_manager.py": config_content,
    }

    for filepath, content in files.items():
        full_path = base_path / filepath
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"[OK] Created: {filepath}")


def create_optics_files(base_path):
    """
    Create optical physics module files with docstrings.

    Parameters
    ----------
    base_path : Path
        Root directory of the project
    """
    print("\n" + "="*80)
    print("CREATING OPTICAL PHYSICS FILES")
    print("="*80 + "\n")

    # tmm_solver.py
    tmm_content = '''"""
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
'''

    # fresnel.py
    fresnel_content = '''"""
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
'''

    files = {
        "src/optics/tmm_solver.py": tmm_content,
        "src/optics/fresnel.py": fresnel_content,
    }

    for filepath, content in files.items():
        full_path = base_path / filepath
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"[OK] Created: {filepath}")


def create_thermal_files(base_path):
    """
    Create thermal physics module files with docstrings.

    Parameters
    ----------
    base_path : Path
        Root directory of the project
    """
    print("\n" + "="*80)
    print("CREATING THERMAL PHYSICS FILES")
    print("="*80 + "\n")

    # ttm_solver.py
    ttm_content = '''"""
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
'''

    # fourier_solver.py
    fourier_content = '''"""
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
'''

    files = {
        "src/thermal/ttm_solver.py": ttm_content,
        "src/thermal/fourier_solver.py": fourier_content,
    }

    for filepath, content in files.items():
        full_path = base_path / filepath
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"[OK] Created: {filepath}")


def create_main_file(base_path):
    """
    Create the main execution script with docstring.

    Parameters
    ----------
    base_path : Path
        Root directory of the project
    """
    print("\n" + "="*80)
    print("CREATING MAIN EXECUTION SCRIPT")
    print("="*80 + "\n")

    main_content = '''"""
===============================================================================
SCRIPT: main.py - Lab Notebook Manager
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Status:         Planning

Purpose:
--------
Main execution script that orchestrates the complete optical-thermal
simulation pipeline for ultrafast laser-material interactions.

This script acts as the "Lab Notebook Manager" by:
1. Loading simulation configuration
2. Initializing sample geometry and material properties
3. Running optical simulation (TMM) to calculate heat generation
4. Running thermal simulation (TTM or Fourier) to compute temperature evolution
5. Saving results with complete metadata for reproducibility

Data Flow:
----------
Config → Geometry → Optics → Thermal → Save Results

1. Load Configuration
   - Read simulation parameters from YAML/JSON config file
   - Validate laser, sample, and solver settings

2. Initialize Geometry
   - Create Sample object with multi-layer stack
   - Generate z-grid for spatial discretization
   - Load material properties (n, k, Cp, rho, kappa) from database

3. Optical Simulation (TMM)
   - Calculate electric field distribution E(z)
   - Compute optical absorption and heat generation Q(z)
   - Apply laser pulse temporal profile to get Q(z,t)

4. Thermal Simulation
   - For metals: Solve Two-Temperature Model (TTM)
     → Coupled electron-phonon heat equations
   - For dielectrics: Solve Fourier heat equation
     → Single-temperature diffusion
   - Compute temperature evolution T(z,t)

5. Post-Processing & Saving
   - Calculate derived quantities (max temperature, heat flux, etc.)
   - Generate publication-quality plots
   - Save data with metadata (config, git commit, timestamps)
   - Export results to 01_experiments/YYYY-MM-DD_experiment_name/

Simulation Types:
-----------------
A. Femtosecond laser on metal (Au, Al, Cu)
   → Use TMM + TTM solver
   → Timescale: femtoseconds to nanoseconds

B. Nanosecond/CW laser on dielectric (SiO₂, Si)
   → Use TMM + Fourier solver
   → Timescale: nanoseconds to milliseconds

Usage:
------
python main.py --config experiments/config.yaml

or programmatically:
>>> from main import run_simulation
>>> results = run_simulation(config_path="experiments/config.yaml")

Expected Output Structure:
--------------------------
01_experiments/2025-12-28_Au_femtosecond_heating/
├── config.yaml              # Copy of input configuration
├── results.h5               # HDF5 file with z_grid, t_grid, T_e, T_p, Q
├── figures/
│   ├── electric_field.pdf   # |E(z)|² distribution
│   ├── heat_generation.pdf  # Q(z) profile
│   ├── temperature_vs_time.pdf
│   └── temperature_vs_depth.pdf
├── metadata.json            # Run metadata (timestamp, git commit, versions)
└── logs/
    └── simulation_log.txt   # Execution log

Notes:
------
- All physical units are SI (meters, seconds, Kelvin, etc.)
- Configuration files use standard units with clear comments
- Metadata tracking ensures reproducibility
- Results are saved in both HDF5 (data) and PDF (figures)

===============================================================================
"""

if __name__ == "__main__":
    print("Main simulation script placeholder.")
    print("Implementation pending.")
'''

    file_path = base_path / "main.py"
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(main_content)
    print(f"[OK] Created: main.py")


def create_config_files(base_path):
    """
    Create configuration files: materials.json, requirements.txt, .gitignore, README.md.

    Parameters
    ----------
    base_path : Path
        Root directory of the project
    """
    print("\n" + "="*80)
    print("CREATING CONFIGURATION FILES")
    print("="*80 + "\n")

    # materials.json
    materials_json = '''{
    "Gold": {
        "description": "Gold (Au) - Noble metal with strong plasmonic response",
        "optical": {
            "wavelength": [400, 500, 600, 700, 800, 900, 1000],
            "n": [1.44, 0.82, 0.18, 0.15, 0.14, 0.13, 0.13],
            "k": [1.89, 2.14, 3.15, 4.08, 5.13, 6.35, 7.65],
            "reference": "Johnson & Christy, Phys. Rev. B 6, 4370 (1972)"
        },
        "thermal": {
            "Cp": 129,
            "Cp_unit": "J/kg-K",
            "rho": 19300,
            "rho_unit": "kg/m^3",
            "kappa": 317,
            "kappa_unit": "W/m-K",
            "gamma": 71,
            "gamma_unit": "J/m^3-K^2",
            "gamma_description": "Electron heat capacity coefficient (C_e = gamma * T_e)",
            "G": 2.3e16,
            "G_unit": "W/m^3-K",
            "G_description": "Electron-phonon coupling constant",
            "reference": "Lin et al., Phys. Rev. B 77, 075133 (2008)"
        }
    },
    "Silicon": {
        "description": "Silicon (Si) - Semiconductor substrate",
        "optical": {
            "wavelength": [400, 500, 600, 700, 800, 900, 1000],
            "n": [5.57, 4.27, 3.96, 3.75, 3.68, 3.63, 3.59],
            "k": [0.38, 0.05, 0.03, 0.02, 0.006, 0.002, 0.001],
            "reference": "Green & Keevers, Prog. Photovolt. 3, 189 (1995)"
        },
        "thermal": {
            "Cp": 712,
            "Cp_unit": "J/kg-K",
            "rho": 2330,
            "rho_unit": "kg/m^3",
            "kappa": 148,
            "kappa_unit": "W/m-K",
            "reference": "Glassbrenner & Slack, Phys. Rev. 134, A1058 (1964)"
        }
    },
    "SiO2": {
        "description": "Silicon Dioxide (SiO2) - Common dielectric layer",
        "optical": {
            "wavelength": [400, 500, 600, 700, 800, 900, 1000],
            "n": [1.47, 1.46, 1.46, 1.45, 1.45, 1.45, 1.45],
            "k": [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            "reference": "Palik, Handbook of Optical Constants (1998)"
        },
        "thermal": {
            "Cp": 730,
            "Cp_unit": "J/kg-K",
            "rho": 2200,
            "rho_unit": "kg/m^3",
            "kappa": 1.4,
            "kappa_unit": "W/m-K",
            "reference": "Incropera & DeWitt, 7th ed."
        }
    }
}
'''

    # requirements.txt
    requirements = '''# Core scientific computing
numpy>=1.24.0
scipy>=1.11.0
matplotlib>=3.7.0

# Data handling
pandas>=2.0.0
h5py>=3.8.0
pyyaml>=6.0

# System utilities
python-dateutil>=2.8.0
psutil>=5.9.0

# Development and testing
jupyter>=1.0.0
pytest>=7.4.0
'''

    # .gitignore
    gitignore = '''# Simulation output (experiments are reproducible from config)
01_experiments/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
ENV/
env/
*.egg-info/
dist/
build/

# Jupyter
.ipynb_checkpoints/

# IDEs
.idea/
.vscode/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Data files (large)
*.hdf5
*.h5

# Logs
*.log
'''

    # README.md
    readme = '''# Optical-Thermal Physics Simulation Framework

**Master's Thesis Research Repository**

## Overview

This repository implements a coupled optical-thermal simulation framework for studying ultrafast laser-material interactions. The code integrates:

1. **Optical Physics Engine** - Transfer Matrix Method (TMM) for multi-layer thin films
2. **Thermal Physics Engine** - Two-Temperature Model (TTM) and Fourier heat diffusion

## Project Structure

```
thesis_repo/
├── 00_materials_db/        # Material properties database (n, k, Cp, rho, kappa)
├── 01_experiments/         # Simulation results (date-stamped experiments)
├── docs/                   # Documentation and theory
├── src/                    # Source code
│   ├── core/               # Shared utilities (geometry, loader, config)
│   ├── optics/             # Optical solvers (TMM, Fresnel)
│   └── thermal/            # Thermal solvers (TTM, Fourier)
├── main.py                 # Main execution script
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## Quick Start

### 1. Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Example Simulation

```bash
python main.py --config experiments/example_config.yaml
```

## Physics Background

### Optical Simulation (TMM)

The Transfer Matrix Method solves Maxwell's equations for stratified media:
- Input: Layer stack (materials, thicknesses), laser wavelength
- Output: Electric field intensity |E(z)|², heat generation Q(z)

### Thermal Simulation

**Two-Temperature Model (Metals):**
- Coupled electron-phonon heat equations
- Valid for femtosecond laser excitation
- Timescale: fs to ns

**Fourier Heat Equation (Dielectrics):**
- Classical thermal diffusion
- Valid for ns/CW laser excitation
- Timescale: ns to ms

## Materials Database

The `00_materials_db/materials.json` file contains:
- Optical properties: Refractive index n(λ), extinction coefficient k(λ)
- Thermal properties: Cp, ρ, κ
- Special properties for metals: γ (electron heat capacity), G (e-ph coupling)

Supported materials:
- **Metals:** Gold, Aluminum, Copper
- **Semiconductors:** Silicon, GaAs
- **Dielectrics:** SiO₂, Al₂O₃

## Workflow

1. **Create configuration file** defining laser and sample parameters
2. **Run `main.py`** to execute optical → thermal simulation
3. **Review results** in `01_experiments/YYYY-MM-DD_name/`
   - HDF5 data files
   - Publication-ready figures
   - Metadata for reproducibility

## Development Status

- [x] Project structure initialized
- [ ] Core utilities implemented
- [ ] Optical solvers implemented
- [ ] Thermal solvers implemented
- [ ] Main pipeline integrated
- [ ] Example simulations validated
- [ ] Documentation completed

## References

### Optical Physics
- Macleod, H. A. "Thin-Film Optical Filters", 4th ed.
- Pettersson et al., J. Appl. Phys. 86, 487 (1999)

### Thermal Physics
- Anisimov et al., Sov. Phys. JETP 39, 375 (1974) - Two-Temperature Model
- Qiu & Tien, J. Heat Transfer 115, 835 (1993) - TTM validation
- Incropera & DeWitt, "Fundamentals of Heat Transfer", 7th ed.

## License

[Your chosen license]

## Contact

Junwoo (Johnny) Jang - [your.email@university.edu]
'''

    files = {
        "00_materials_db/materials.json": materials_json,
        "requirements.txt": requirements,
        ".gitignore": gitignore,
        "README.md": readme,
    }

    for filepath, content in files.items():
        full_path = base_path / filepath
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"[OK] Created: {filepath}")


def create_experiment_readme(base_path):
    """
    Create README in 01_experiments directory.

    Parameters
    ----------
    base_path : Path
        Root directory of the project
    """
    experiments_readme = '''# Experiments Directory

This directory contains simulation results organized by date and experiment name.

## Naming Convention

Each experiment folder should follow the format:
```
YYYY-MM-DD_descriptive_name/
```

Example:
```
2025-12-28_Au_femtosecond_100nm_800nm/
```

## Experiment Folder Structure

Each experiment directory should contain:
- `config.yaml` - Complete simulation configuration
- `results.h5` - HDF5 file with numerical data
- `figures/` - Publication-ready plots
- `metadata.json` - Run metadata (timestamp, git commit, package versions)
- `logs/` - Execution logs

## Reproducibility

To reproduce an experiment:
```bash
python main.py --config 01_experiments/2025-12-28_experiment_name/config.yaml
```

## Git Note

This directory is in `.gitignore` because:
1. Results are large binary files
2. Experiments are reproducible from configuration files
3. Configurations are version-controlled

For important results, manually add specific experiments to git if needed.
'''

    readme_path = base_path / "01_experiments" / "README.md"
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(experiments_readme)
    print(f"[OK] Created: 01_experiments/README.md")


def print_summary(base_path):
    """
    Print summary of created structure.

    Parameters
    ----------
    base_path : Path
        Root directory of the project
    """
    print("\n" + "="*80)
    print("PROJECT STRUCTURE CREATED SUCCESSFULLY!")
    print("="*80)
    print(f"\nProject location: {base_path.absolute()}\n")

    print("Directory structure:")
    print(f"{base_path.name}/")
    print("├── 00_materials_db/")
    print("│   └── materials.json")
    print("├── 01_experiments/")
    print("│   └── README.md")
    print("├── docs/")
    print("├── src/")
    print("│   ├── __init__.py")
    print("│   ├── core/")
    print("│   │   ├── __init__.py")
    print("│   │   ├── geometry.py")
    print("│   │   ├── loader.py")
    print("│   │   └── config_manager.py")
    print("│   ├── optics/")
    print("│   │   ├── __init__.py")
    print("│   │   ├── tmm_solver.py")
    print("│   │   └── fresnel.py")
    print("│   └── thermal/")
    print("│       ├── __init__.py")
    print("│       ├── ttm_solver.py")
    print("│       └── fourier_solver.py")
    print("├── main.py")
    print("├── requirements.txt")
    print("├── .gitignore")
    print("└── README.md")

    print("\n" + "="*80)
    print("NEXT STEPS")
    print("="*80)
    print("\n1. Navigate to the project directory:")
    print(f"   cd {base_path.name}")
    print("\n2. Create and activate virtual environment:")
    print("   python -m venv venv")
    print("   source venv/bin/activate  # Windows: venv\\Scripts\\activate")
    print("\n3. Install dependencies:")
    print("   pip install -r requirements.txt")
    print("\n4. Start implementing the modules in this order:")
    print("   a. src/core/loader.py - Material database loader")
    print("   b. src/core/geometry.py - Sample and grid definition")
    print("   c. src/core/config_manager.py - Configuration handler")
    print("   d. src/optics/fresnel.py - Fresnel coefficients")
    print("   e. src/optics/tmm_solver.py - Transfer Matrix Method")
    print("   f. src/thermal/fourier_solver.py - Classical heat diffusion")
    print("   g. src/thermal/ttm_solver.py - Two-Temperature Model")
    print("   h. main.py - Pipeline orchestration")
    print("\n5. Review the comprehensive docstrings in each file for implementation guidance")
    print("\n" + "="*80)


def main():
    """
    Main execution function.
    """
    try:
        # Create directory structure
        base_path = create_directory_structure()

        # Create Python package files
        create_init_files(base_path)

        # Create source code files with docstrings
        create_core_files(base_path)
        create_optics_files(base_path)
        create_thermal_files(base_path)
        create_main_file(base_path)

        # Create configuration files
        create_config_files(base_path)
        create_experiment_readme(base_path)

        # Print summary
        print_summary(base_path)

    except Exception as e:
        print(f"\n[ERROR] Error during project setup: {e}")
        raise


if __name__ == "__main__":
    main()
