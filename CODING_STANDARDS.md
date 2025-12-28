# Lab Notebook Coding Standards

## Purpose

This document defines the mandatory coding standards for the thermal transport research repository. These standards ensure reproducibility, traceability, and professional-quality documentation suitable for academic research.

## Core Principles

1. **Reproducibility First:** Every experiment must be fully reproducible from saved metadata
2. **Physics-First Documentation:** Code explains the physics, not just the syntax
3. **Explicit Units:** All physical quantities have units explicitly stated
4. **Traceability:** Every run is logged, timestamped, and version-controlled

---

## 1. File Header Requirements

### Mandatory Header for All Scripts

Every Python script MUST begin with this header structure:

```python
"""
===============================================================================
[EXPERIMENT/MODULE]: [Name]
===============================================================================
Author:         [Your Full Name]
Date Created:   YYYY-MM-DD
Last Modified:  YYYY-MM-DD
Thesis Section: Chapter X - [Section Name]
Status:         [Planning | In Progress | Complete | Deprecated]

Purpose:
--------
[1-2 sentence description of what this file does]

Physics Background:
-------------------
[Key equations and physical principles used]
Example:
Fourier's Law: q = -κ ∇T
Newton's Law of Cooling: dT/dt = -h*A/(m*C_p) * (T - T_amb)

Expected Results:
-----------------
[What you expect to compute or observe]

Notes:
------
[Important assumptions, limitations, or references]

===============================================================================
"""
```

### Status Labels

- **Planning:** Experiment design phase, not yet implemented
- **In Progress:** Actively being developed or debugged
- **Complete:** Finished and validated
- **Deprecated:** Superseded by newer version, kept for reference

---

## 2. Docstring Requirements

### Function/Method Docstrings

Use NumPy-style docstrings with a **Physics** section:

```python
def calculate_thermal_diffusivity(k, rho, Cp):
    """
    Calculate thermal diffusivity from material properties.

    Physics:
    --------
    Thermal diffusivity α is defined as:
        α = k / (ρ * C_p)  [m^2/s]

    This parameter controls the rate of heat diffusion through a material
    and appears in the transient heat equation: ∂T/∂t = α ∇²T

    Parameters
    ----------
    k : float
        Thermal conductivity [W/m-K]
    rho : float
        Density [kg/m^3]
    Cp : float
        Specific heat capacity [J/kg-K]

    Returns
    -------
    alpha : float
        Thermal diffusivity [m^2/s]

    Raises
    ------
    ValueError
        If any input is non-positive (non-physical)

    Notes
    -----
    Typical values:
    - Metals: 10^-5 to 10^-4 m^2/s
    - Insulators: 10^-7 to 10^-6 m^2/s

    References
    ----------
    [1] Incropera & DeWitt, "Fundamentals of Heat Transfer", 7th ed.

    Examples
    --------
    >>> alpha = calculate_thermal_diffusivity(401, 8960, 385)
    >>> print(f"Copper: {alpha:.2e} m^2/s")
    Copper: 1.16e-04 m^2/s
    """
    # Validation
    if k <= 0 or rho <= 0 or Cp <= 0:
        raise ValueError("All thermal properties must be positive")

    # Calculation
    alpha = k / (rho * Cp)

    return alpha
```

### Required Sections

1. **Physics:** Mathematical equations and physical meaning
2. **Parameters:** Type, description, and **UNITS**
3. **Returns:** Type, description, and **UNITS**
4. **Raises:** Expected exceptions
5. **Notes:** Typical values, assumptions
6. **References:** Citations for equations/data
7. **Examples:** Working code snippet

---

## 3. Units Policy

### Always Specify Units

**Rule:** Every physical quantity MUST have units specified.

**Methods to specify units:**
1. In variable names: `T_kelvin`, `k_W_per_m_K`
2. In comments: `T = 373.15  # [K]`
3. In docstrings: `T_initial : float [K]`
4. In config files: `temperature: 373.15  # K`

### SI Units as Default

All internal calculations use SI units:
- Temperature: Kelvin (K)
- Length: meters (m)
- Time: seconds (s)
- Mass: kilograms (kg)
- Energy: Joules (J)
- Power: Watts (W)

Use `src.core.units` for conversions to/from other unit systems.

### Validation

Always validate physical constraints:

```python
if T < 0:  # K
    raise ValueError(f"Temperature {T} K is below absolute zero")

if k <= 0:  # W/m-K
    raise ValueError(f"Thermal conductivity must be positive: {k}")
```

---

## 4. Logging vs Print Statements

### Strict Rule: NO print() Except in __main__

**Allowed:**
```python
# In __main__ for user-facing output
if __name__ == "__main__":
    print("Experiment complete!")
    print(f"Results saved to {output_dir}")
```

**FORBIDDEN:**
```python
# NEVER do this in functions/classes
def my_function():
    print("Debug message")  # ❌ WRONG
    print(f"Temperature: {T}")  # ❌ WRONG
```

### Always Use Logger

**Correct approach:**
```python
from src.core.logging_setup import get_logger

logger = get_logger(__name__, log_dir="logs")

def my_function(T):
    logger.info(f"Starting calculation at T={T} K")
    logger.debug(f"Intermediate value: {x}")
    logger.warning("Temperature exceeds maximum")
    logger.error("Calculation failed")
```

### Log Levels

- **DEBUG:** Detailed diagnostic information
- **INFO:** Confirmation that things are working (default)
- **WARNING:** Something unexpected but not critical
- **ERROR:** Serious problem, function failed
- **CRITICAL:** Program may crash

---

## 5. Configuration Management

### No Magic Numbers in Code

**FORBIDDEN:**
```python
# ❌ WRONG
temperature = 373.15
timestep = 0.1
```

**REQUIRED:**
```python
# ✓ CORRECT
config = load_config("config.yaml")
temperature = config['simulation']['temperature']['initial']
timestep = config['simulation']['time']['timestep']
```

### Config File Structure

All experiments must have a `config.yaml`:

```yaml
metadata:
  experiment_name: "descriptive_name"
  operator: "JJ"
  date: "2025-01-15"

simulation:
  temperature:
    initial: 373.15  # K
    ambient: 293.15  # K
  time:
    duration: 100    # s
    timestep: 0.1    # s
```

### Document Physical Meaning

Each parameter in config files should have a comment explaining its physical meaning and units.

---

## 6. Metadata Requirements

### Every Experiment MUST Use MetadataTracker

**Mandatory structure:**

```python
from src.core.metadata import MetadataTracker

tracker = MetadataTracker(experiment_dir=".")
tracker.start()

# Record all input parameters
tracker.add_parameter("thermal_conductivity", 401.0, "W/m-K")
tracker.add_parameter("sample_length", 0.05, "m")

# ... run experiment ...

# Record all output results
tracker.add_result("final_temperature", 295.3, "K")
tracker.add_result("relaxation_time", 15.2, "s")

# Save at the end
tracker.save()  # Creates metadata/run_YYYYMMDD_HHMMSS.json
```

### What Gets Captured Automatically

The MetadataTracker automatically records:
- Run ID (unique identifier)
- Start and end timestamps
- Execution duration
- Python version and executable path
- Operating system
- CPU count and RAM
- Installed package versions
- Git commit hash and branch
- Whether git repo has uncommitted changes

### What You Must Record Manually

- All experimental parameters (inputs)
- All computed results (outputs)
- Material properties used
- Any special conditions or notes

---

## 7. File Naming Conventions

### Experiment Directories

Format: `YYYY-MM-DD_descriptive_name`

Examples:
- `2025-01-15_thermal_decay_copper`
- `2025-02-20_interface_conductance_SiO2_Si`
- `2025-03-10_time_domain_thermoreflectance`

### Python Scripts

- Use lowercase with underscores: `thermal_decay_analysis.py`
- Be descriptive: `fit_conductivity_temperature_dependence.py`
- Avoid abbreviations unless standard (TEM, XRD, TDTR)

### Data Files

Format: `description_YYYYMMDD.ext`

Examples:
- `temperature_profile_20250115.csv`
- `simulation_results_20250115.h5`
- `conductivity_vs_temp_20250115.txt`

### Figures

Format: `plot_type_descriptor_YYYYMMDD.pdf`

Examples:
- `thermal_decay_copper_300K_20250115.pdf`
- `conductivity_vs_temperature_20250115.pdf`

---

## 8. Version Control

### Git Commit Requirements

**Commit frequently with descriptive messages:**

```bash
# Good commit messages
git commit -m "Add thermal decay simulation for copper samples"
git commit -m "Fix thermal diffusivity calculation in units module"
git commit -m "Update config parser to handle nested YAML structures"

# Bad commit messages (avoid)
git commit -m "update"
git commit -m "fixes"
git commit -m "wip"
```

### What to Commit

**DO commit:**
- All source code (`src/`)
- Experiment scripts (`01_experiments/*/run_experiment.py`)
- Configuration files (`*.yaml`, `*.json`)
- Documentation (`.md` files)
- requirements.txt, .gitignore

**DO NOT commit:**
- Large data files (`*.csv`, `*.hdf5`, `*.h5`)
- Generated figures (`*.pdf`, `*.png`)
- Log files (`*.log`)
- Virtual environment (`venv/`)
- Python cache (`__pycache__/`, `*.pyc`)

### Git Best Practices

1. Commit before starting new experiments
2. Tag major milestones: `git tag v1.0-chapter3-complete`
3. Write meaningful branch names: `feature/heat-equation-solver`
4. Never force push to main: `git push --force` ❌

---

## 9. Code Organization

### Import Order

1. Standard library
2. Third-party packages
3. Local modules

```python
# Standard library
import sys
from pathlib import Path
from datetime import datetime

# Third-party
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

# Local
from src.core.logging_setup import get_logger
from src.core.config import load_config
from src.simulation.thermal_decay import calculate_thermal_decay
```

### Function Length

- Functions should be < 50 lines
- If longer, break into sub-functions
- Each function does ONE thing

### Comments

**Explain WHY, not WHAT:**

```python
# ✓ GOOD: Explains physical reasoning
# Use implicit scheme for stability at large timesteps
T_new = solve_implicit(T, dt, dx, alpha)

# ❌ BAD: Just repeats the code
# Call the solve_implicit function
T_new = solve_implicit(T, dt, dx, alpha)
```

---

## 10. Testing

### Validate Physics

Add physical sanity checks:

```python
# Energy conservation check
energy_in = calculate_energy_input()
energy_out = calculate_energy_output()
energy_stored = calculate_stored_energy()

if abs((energy_in - energy_out - energy_stored) / energy_in) > 0.01:
    logger.warning("Energy conservation violated by > 1%")
```

### Test with Known Solutions

```python
# Test against analytical solution for 1D heat equation
T_numerical = solve_heat_equation_1d(...)
T_analytical = analytical_solution_1d(...)

error = np.max(np.abs(T_numerical - T_analytical))
assert error < 1e-6, f"Error too large: {error}"
```

---

## 11. LaTeX in Plots

### Use LaTeX for Symbols

```python
# Temperature
ax.set_xlabel(r'$T$ [K]')

# Thermal conductivity (kappa)
ax.set_ylabel(r'$\kappa$ [W/m-K]')

# Thermal diffusivity (alpha)
ax.set_title(r'Thermal Diffusivity $\alpha = \kappa / (\rho C_p)$')

# Heat flux
ax.set_ylabel(r'$q$ [W/m$^2$]')

# Gradient
ax.set_xlabel(r'$\nabla T$ [K/m]')
```

### Common Greek Symbols

- α (alpha): `r'$\alpha$'` - Thermal diffusivity
- κ (kappa): `r'$\kappa$'` - Thermal conductivity
- ρ (rho): `r'$\rho$'` - Density
- τ (tau): `r'$\tau$'` - Time constant
- ∇ (nabla): `r'$\nabla$'` - Gradient

---

## 12. Checklist Before Committing

- [ ] File header complete (Author, Date, Purpose, Status)
- [ ] All functions have docstrings with Physics section
- [ ] Units specified for all physical quantities
- [ ] No print() statements (except in __main__)
- [ ] All parameters in config.yaml, not hardcoded
- [ ] MetadataTracker used and saved
- [ ] Logger initialized and used
- [ ] Physical validation checks included
- [ ] Code tested and working
- [ ] Git commit message is descriptive

---

## Summary

Following these standards ensures:
- **Reproducibility:** Any experiment can be re-run exactly
- **Traceability:** Know when, why, and how each analysis was done
- **Professionalism:** Code is publication-quality
- **Efficiency:** Future you (and collaborators) can understand the code

When in doubt, ask: "If I read this code in 6 months, will I understand the physics and be able to reproduce the results?"
