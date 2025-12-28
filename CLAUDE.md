# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

JJ_Research_Code_Hub is a Master's thesis research repository focused on thermal transport and heat transfer. The project follows a "Lab Notebook" coding style with extreme emphasis on reproducibility, documentation, and physics-first design.

**Research Domain:** Thermal Transport / Heat Transfer
**Primary Tools:** Python, NumPy, SciPy, Matplotlib with LaTeX

## Critical Coding Standards

### 1. MANDATORY FILE HEADERS

ALL Python scripts MUST include:
```python
"""
===============================================================================
EXPERIMENT/MODULE: [Name]
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   YYYY-MM-DD
Last Modified:  YYYY-MM-DD
Thesis Section: Chapter X - [Section Name]
Status:         [Planning | In Progress | Complete | Deprecated]

Purpose:
--------
[Description]

Physics Background:
-------------------
[Key equations with LaTeX]

Expected Results:
-----------------
[What to expect]
===============================================================================
"""
```

### 2. DOCSTRINGS MUST INCLUDE PHYSICS

Every function needs:
- **Physics section** with equations in LaTeX
- **All parameters with UNITS explicitly stated**
- **Physical validation rules**
- **Example usage with actual values**

Example:
```python
def calculate_thermal_diffusivity(k, rho, Cp):
    """
    Calculate thermal diffusivity from material properties.

    Physics:
    --------
    α = k / (ρ × C_p)  [m^2/s]

    Parameters
    ----------
    k : float
        Thermal conductivity [W/m-K]
    rho : float
        Density [kg/m^3]
    Cp : float
        Specific heat [J/kg-K]

    Returns
    -------
    alpha : float
        Thermal diffusivity [m^2/s]
    """
```

### 3. LOGGING NOT PRINT

**CRITICAL RULE:** NEVER use `print()` except in `__main__` for CLI output.

**Always use:**
```python
from src.core.logging_setup import get_logger
logger = get_logger(__name__, log_dir="logs")
logger.info("Simulation started")
logger.debug(f"Temperature: {T} K")
```

### 4. CONFIGURATION FILES

All parameters must be in `config.yaml`, NOT hardcoded:

```python
# ✓ CORRECT
from src.core.config import load_config
config = load_config("config.yaml")
T_initial = config['simulation']['temperature']['initial']

# ❌ WRONG
T_initial = 373.15  # Magic number!
```

### 5. METADATA TRACKING

Every experiment script MUST use MetadataTracker:

```python
from src.core.metadata import MetadataTracker

tracker = MetadataTracker(experiment_dir=".")
tracker.start()  # At beginning

tracker.add_parameter("thermal_conductivity", 401.0, "W/m-K")
tracker.add_result("final_temperature", 295.3, "K")

tracker.save()  # At end
```

### 6. UNITS POLICY

**SI units for all calculations:**
- Temperature: K (Kelvin)
- Thermal conductivity: W/m-K
- Specific heat: J/kg-K
- Density: kg/m³
- Thermal diffusivity: m²/s

**Always specify units:**
```python
T = 373.15  # [K]
k = 401.0   # [W/m-K]

# Or in variable names:
T_kelvin = 373.15
k_W_per_m_K = 401.0
```

## Environment Setup

```bash
# Activate virtual environment (Windows)
venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Directory Structure

```
JJ_Research_Code_Hub/
├── 01_experiments/              # Date-stamped experiments (YYYY-MM-DD_name)
│   └── 2025-01-15_thermal_decay_demo/
│       ├── config.yaml          # Experiment parameters
│       ├── run_experiment.py    # Main script
│       ├── logs/                # Auto-generated logs
│       ├── data/                # Generated data
│       ├── figures/             # Publication figures
│       └── metadata/            # Auto-saved metadata
│
├── src/                         # Core reusable code
│   ├── core/                    # Utilities
│   │   ├── logging_setup.py
│   │   ├── config.py
│   │   ├── metadata.py
│   │   └── units.py
│   ├── simulation/              # Physics models
│   │   ├── thermal_decay.py
│   │   ├── material_properties.py
│   │   └── heat_equation.py
│   ├── data_processing/         # Data loaders
│   └── visualization/           # Plotting
│       ├── theme.py
│       └── thermal_plots.py
│
├── templates/                   # Code templates
├── docs/                        # Documentation
└── CODING_STANDARDS.md          # Detailed standards
```

## Running Examples

### Run the Demo Experiment
```bash
cd 01_experiments/2025-01-15_thermal_decay_demo
python run_experiment.py
```

This demonstrates the complete pipeline:
1. Load config.yaml
2. Initialize logging and metadata tracking
3. Get material properties
4. Run thermal decay simulation
5. Generate publication-quality figure
6. Save data and metadata

### Start a New Experiment

```bash
cd 01_experiments
cp -r ../templates/experiment_template 2025-01-20_my_experiment
cd 2025-01-20_my_experiment
# Edit config.yaml and run_experiment.py
python run_experiment.py
```

## Key Utilities and Usage

### 1. Configuration Loading
```python
from src.core.config import load_config
config = load_config("config.yaml")
```

### 2. Logging Setup
```python
from src.core.logging_setup import get_logger
logger = get_logger(__name__, log_dir="logs")
logger.info("Starting experiment")
```

### 3. Metadata Tracking
```python
from src.core.metadata import MetadataTracker
tracker = MetadataTracker(experiment_dir=".")
tracker.start()
tracker.add_parameter("name", value, "unit")
tracker.save()
```

### 4. Unit Conversions
```python
from src.core.units import ThermalUnits
units = ThermalUnits()
T_celsius = units.kelvin_to_celsius(373.15)  # 100.0
```

### 5. Material Properties
```python
from src.simulation.material_properties import get_material
copper = get_material("copper", temperature=300)
print(f"k = {copper['k']} W/m-K")
```

### 6. Thermal Simulations
```python
from src.simulation.thermal_decay import calculate_thermal_decay
T = calculate_thermal_decay(T_initial, T_ambient, tau, t_array)
```

### 7. Publication Plotting
```python
from src.visualization.theme import apply_publication_style
apply_publication_style(latex=True, style='thesis')
```

## Common Physics Equations

### Fourier's Law
```
q = -κ ∇T
```
Heat flux is proportional to temperature gradient.

### Heat Equation
```
∂T/∂t = α ∇²T
```
Transient heat conduction.

### Newton's Law of Cooling
```
T(t) = T_amb + (T_0 - T_amb) × exp(-t/τ)
```
Exponential temperature decay.

### Thermal Diffusivity
```
α = κ / (ρ × C_p)
```
Rate of heat diffusion.

## When Creating New Code

1. **Start from template:** Use `templates/script_template.py`
2. **Complete header:** Fill in Author, Date, Purpose, Physics Background
3. **Import utilities:** Use existing modules from `src/`
4. **Use logger:** NOT print statements
5. **Load config:** From `config.yaml`
6. **Initialize tracker:** MetadataTracker for reproducibility
7. **Validate physics:** Check T > 0 K, k > 0, etc.
8. **Save outputs:** Data, figures, AND metadata

## File Naming Conventions

- **Experiments:** `YYYY-MM-DD_descriptive_name/`
- **Scripts:** `lowercase_with_underscores.py`
- **Data:** `description_YYYYMMDD.csv`
- **Figures:** `plot_type_descriptor_YYYYMMDD.pdf`

## Git Workflow

```bash
# Before starting work
git status
git pull

# After making changes
git add src/simulation/new_module.py
git commit -m "Add thermal boundary resistance model"
git push

# DO NOT commit:
# - Large data files (*.csv, *.hdf5)
# - Generated figures (*.pdf, *.png)
# - Logs (*.log)
```

## LaTeX Symbols in Plots

Common thermal physics symbols:
- `r'$T$'` - Temperature
- `r'$\kappa$'` - Thermal conductivity (kappa)
- `r'$\alpha$'` - Thermal diffusivity (alpha)
- `r'$\rho$'` - Density (rho)
- `r'$C_p$'` - Specific heat
- `r'$\nabla T$'` - Temperature gradient

## Common Tasks

### Add a new material to database
Edit `src/simulation/material_properties.py`:
```python
MATERIAL_DATABASE["silicon"] = {
    "k": 148.0,
    "rho": 2330.0,
    "Cp": 712.0,
    "description": "Crystalline silicon",
    "reference": "Your source"
}
```

### Create custom plot style
Edit `src/visualization/theme.py` or create new function.

### Add unit conversion
Edit `src/core/units.py` and add method to `ThermalUnits` class.

## References

See:
- **CODING_STANDARDS.md** - Complete coding rules
- **README.md** - Project overview and setup
- **docs/theory/** - Mathematical derivations
- **docs/references/references.bib** - Citations

## Installed Packages

Core:
- numpy, scipy, matplotlib
- pandas, h5py, pyyaml
- psutil, python-dateutil

Development:
- jupyter, black, pytest
