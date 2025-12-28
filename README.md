# Thermal Transport Research - Master's Thesis Repository

**Author:** Junwoo (Johnny) Jang
**Institution:** [Your University]
**Research Focus:** Thermal Transport and Heat Transfer

## Overview

This repository contains all code, simulations, data analysis, and documentation for my Master's thesis research on thermal transport phenomena. The project follows a "Lab Notebook" coding style with extreme emphasis on reproducibility, documentation, and physics-first design.

## Quick Start

### 1. Setup Environment

```bash
# Clone the repository
git clone [your-repo-url]
cd JJ_Research_Code_Hub

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Verify Installation

```bash
# Run the demonstration experiment
cd 01_experiments/2025-01-15_thermal_decay_demo
python run_experiment.py
```

This will generate:
- `figures/thermal_decay.pdf` - Publication-ready plot
- `data/thermal_decay_data.txt` - Simulation results
- `metadata/run_*.json` - Complete experiment metadata
- `logs/log_*.log` - Execution log

### 3. LaTeX Support (Optional but Recommended)

For best results with publication figures, install a LaTeX distribution:
- **Windows:** MiKTeX or TeX Live
- **Mac:** MacTeX
- **Linux:** `sudo apt-get install texlive-full`

Then set `latex: true` in your experiment config files.

## Repository Structure

```
JJ_Research_Code_Hub/
├── 01_experiments/          # Date-stamped experiment runs
│   └── YYYY-MM-DD_name/     # Each experiment is self-contained
│       ├── config.yaml      # Experiment parameters
│       ├── run_experiment.py
│       ├── logs/            # Timestamped execution logs
│       ├── data/            # Generated/processed data
│       ├── figures/         # Publication-ready figures
│       └── metadata/        # Auto-generated run metadata
│
├── src/                     # Core reusable codebase
│   ├── core/                # Utilities (logging, config, metadata, units)
│   ├── simulation/          # Physics models and solvers
│   ├── data_processing/     # Data import and cleaning
│   └── visualization/       # Publication-quality plotting
│
├── templates/               # Templates for new experiments
├── docs/                    # Theory, equations, references
├── notebooks/               # Jupyter notebooks for analysis
└── tests/                   # Unit tests
```

## Starting a New Experiment

1. **Copy the template:**
   ```bash
   cd 01_experiments
   cp -r ../templates/YYYY-MM-DD_experiment_template 2025-01-20_my_experiment
   cd 2025-01-20_my_experiment
   ```

2. **Edit `config.yaml`:**
   - Set experiment metadata (name, date, thesis section)
   - Configure simulation parameters
   - Specify material properties
   - Define plotting preferences

3. **Modify `run_experiment.py`:**
   - Use the template structure
   - Import required utilities from `src/`
   - Follow the Lab Notebook coding style (see CODING_STANDARDS.md)

4. **Run your experiment:**
   ```bash
   python run_experiment.py
   ```

5. **Review outputs:**
   - Check `logs/` for execution details
   - Review `figures/` for plots
   - Examine `metadata/` for complete parameter record

## Key Utilities

### Configuration Management
```python
from src.core.config import load_config
config = load_config("config.yaml")
T_initial = config['simulation']['temperature']['initial']
```

### Logging
```python
from src.core.logging_setup import get_logger
logger = get_logger(__name__, log_dir="logs")
logger.info("Simulation started")
```

### Metadata Tracking
```python
from src.core.metadata import MetadataTracker
tracker = MetadataTracker(experiment_dir=".")
tracker.start()
tracker.add_parameter("thermal_conductivity", 401.0, "W/m-K")
tracker.save()
```

### Material Properties
```python
from src.simulation.material_properties import get_material
copper = get_material("copper", temperature=300)
print(f"k = {copper['k']} W/m-K")
```

### Thermal Simulations
```python
from src.simulation.thermal_decay import calculate_thermal_decay
T = calculate_thermal_decay(T_initial=373.15, T_ambient=293.15, tau=15.0, t_array=t)
```

### Publication Plotting
```python
from src.visualization.theme import apply_publication_style
apply_publication_style(latex=True, style='thesis')
# Now all plots use thesis-quality formatting
```

## Coding Standards

**This repository enforces strict coding standards for reproducibility.**

All code must follow the "Lab Notebook" style:

1. **File Headers:** Author, Date, Purpose, Thesis Section, Status
2. **Docstrings:** Physics equations, units for all parameters
3. **Logging:** NO print() statements, use logger
4. **Configuration:** All parameters in config.yaml
5. **Metadata:** Auto-save system info, git state, parameters

See [CODING_STANDARDS.md](CODING_STANDARDS.md) for complete details.

## Thesis Sections

| Chapter | Focus | Experiments |
|---------|-------|-------------|
| Chapter 1 | Introduction | - |
| Chapter 2 | Theory & Background | docs/theory/ |
| Chapter 3 | Thermal Characterization | 01_experiments/2025-01-*_decay_* |
| Chapter 4 | Materials Analysis | TBD |
| Chapter 5 | Results & Discussion | TBD |

## Common Physics

### Equations
- **Fourier's Law:** q = -κ ∇T
- **Heat Equation:** ∂T/∂t = α ∇²T
- **Newton's Cooling:** dT/dt = -h*A/(m*Cp) * (T - T_amb)
- **Thermal Diffusivity:** α = κ / (ρ * Cp)

### Units (SI)
- Temperature: K (Kelvin)
- Thermal conductivity κ: W/m-K
- Specific heat Cp: J/kg-K
- Density ρ: kg/m³
- Thermal diffusivity α: m²/s

## Contributing

When adding code to `src/`:
1. Follow existing module structure
2. Include complete docstrings with physics
3. Add unit tests in `tests/`
4. Document in module-level docstring

## References

See `docs/references/references.bib` for citations.

## License

[Your chosen license]

## Contact

Junwoo (Johnny) Jang - [your.email@university.edu]
