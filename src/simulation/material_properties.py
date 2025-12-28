"""
===============================================================================
MODULE: material_properties.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Last Modified:  2025-12-28
Status:         Complete

Purpose:
--------
Database of thermal properties for common materials.
Provides thermal conductivity (k), density (rho), and specific heat (Cp).

Usage:
------
from src.simulation.material_properties import get_material

copper = get_material("copper", temperature=300)
print(f"k = {copper['k']} W/m-K")
===============================================================================
"""

from typing import Dict, Any, Optional
from src.core.logging_setup import get_logger
from src.core.units import ThermalUnits

logger = get_logger(__name__)
units = ThermalUnits()


# Material database at 300 K (room temperature)
MATERIAL_DATABASE: Dict[str, Dict[str, Any]] = {
    "copper": {
        "k": 401.0,      # Thermal conductivity [W/m-K]
        "rho": 8960.0,   # Density [kg/m^3]
        "Cp": 385.0,     # Specific heat [J/kg-K]
        "description": "Pure copper (99.9%)",
        "reference": "Incropera & DeWitt, 7th ed."
    },
    "aluminum": {
        "k": 237.0,
        "rho": 2700.0,
        "Cp": 903.0,
        "description": "Pure aluminum",
        "reference": "Incropera & DeWitt, 7th ed."
    },
    "silicon": {
        "k": 148.0,
        "rho": 2330.0,
        "Cp": 712.0,
        "description": "Crystalline silicon",
        "reference": "Incropera & DeWitt, 7th ed."
    },
    "stainless_steel": {
        "k": 15.0,
        "rho": 7900.0,
        "Cp": 477.0,
        "description": "Stainless steel (304)",
        "reference": "Incropera & DeWitt, 7th ed."
    },
    "water": {
        "k": 0.606,
        "rho": 997.0,
        "Cp": 4179.0,
        "description": "Water (liquid, 300 K)",
        "reference": "NIST WebBook"
    },
    "air": {
        "k": 0.026,
        "rho": 1.177,
        "Cp": 1007.0,
        "description": "Air (1 atm, 300 K)",
        "reference": "NIST WebBook"
    }
}


def get_material(name: str, temperature: Optional[float] = 300.0) -> Dict[str, Any]:
    """
    Retrieve thermal properties for a material from the database.

    Parameters
    ----------
    name : str
        Material name (case-insensitive). Options: copper, aluminum, silicon,
        stainless_steel, water, air
    temperature : float, optional
        Temperature for property lookup [K]. Currently returns room-temperature
        values; future versions will support T-dependent properties. Default: 300 K

    Returns
    -------
    properties : dict
        Dictionary with keys:
        - 'k': Thermal conductivity [W/m-K]
        - 'rho': Density [kg/m^3]
        - 'Cp': Specific heat [J/kg-K]
        - 'alpha': Thermal diffusivity [m^2/s] (calculated)
        - 'description': Material description
        - 'reference': Data source
        - 'temperature': Temperature of properties [K]

    Raises
    ------
    ValueError
        If material name is not in database

    Examples
    --------
    >>> copper = get_material("copper")
    >>> print(f"Copper k = {copper['k']} W/m-K")
    Copper k = 401.0 W/m-K
    >>> print(f"Thermal diffusivity = {copper['alpha']:.2e} m^2/s")
    Thermal diffusivity = 1.16e-04 m^2/s
    """
    name_lower = name.lower()

    if name_lower not in MATERIAL_DATABASE:
        available = ', '.join(MATERIAL_DATABASE.keys())
        raise ValueError(
            f"Material '{name}' not found in database. "
            f"Available materials: {available}"
        )

    # Get base properties
    props = MATERIAL_DATABASE[name_lower].copy()

    # Calculate thermal diffusivity
    alpha = units.calculate_thermal_diffusivity(
        k=props['k'],
        rho=props['rho'],
        Cp=props['Cp']
    )

    props['alpha'] = alpha
    props['temperature'] = temperature

    logger.info(f"Retrieved properties for {name} at {temperature} K")
    logger.debug(f"  k={props['k']} W/m-K, rho={props['rho']} kg/m^3, Cp={props['Cp']} J/kg-K")

    return props


def list_materials() -> list:
    """
    List all available materials in the database.

    Returns
    -------
    materials : list of str
        List of material names

    Examples
    --------
    >>> from src.simulation.material_properties import list_materials
    >>> materials = list_materials()
    >>> print(materials)
    ['copper', 'aluminum', 'silicon', 'stainless_steel', 'water', 'air']
    """
    return list(MATERIAL_DATABASE.keys())


logger.info("material_properties module imported successfully")
