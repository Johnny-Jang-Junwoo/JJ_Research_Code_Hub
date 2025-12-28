"""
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
