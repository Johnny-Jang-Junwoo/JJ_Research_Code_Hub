# Optical-Thermal Physics Simulation Framework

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
source venv/bin/activate  # On Windows: venv\Scripts\activate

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
