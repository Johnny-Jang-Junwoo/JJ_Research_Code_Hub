"""
===============================================================================
MODULE: units.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Last Modified:  2025-12-28
Status:         Complete

Purpose:
--------
Unit conversion utilities for thermal transport research.
Provides conversions for temperature, thermal conductivity, specific heat,
thermal diffusivity, and energy with physical validation.

Usage:
------
from src.core.units import ThermalUnits

units = ThermalUnits()
T_celsius = units.kelvin_to_celsius(373.15)  # 100.0
k_SI = units.convert_thermal_conductivity(401, "W/m-K", "W/cm-K")

===============================================================================
"""

from typing import Union
from src.core.logging_setup import get_logger

logger = get_logger(__name__)


class ThermalUnits:
    """
    Thermal physics unit conversion utilities.

    Provides methods for converting between common units in thermal transport
    research, with physical validation to prevent non-physical values.

    Methods
    -------
    kelvin_to_celsius(T_kelvin)
        Convert temperature from Kelvin to Celsius
    celsius_to_kelvin(T_celsius)
        Convert temperature from Celsius to Kelvin
    kelvin_to_fahrenheit(T_kelvin)
        Convert temperature from Kelvin to Fahrenheit
    fahrenheit_to_kelvin(T_fahrenheit)
        Convert temperature from Fahrenheit to Kelvin
    convert_thermal_conductivity(k, from_unit, to_unit)
        Convert thermal conductivity between units
    convert_specific_heat(Cp, from_unit, to_unit)
        Convert specific heat between units
    calculate_thermal_diffusivity(k, rho, Cp)
        Calculate thermal diffusivity from properties

    Examples
    --------
    >>> units = ThermalUnits()
    >>> T_C = units.kelvin_to_celsius(373.15)
    >>> print(f"Temperature: {T_C} °C")
    Temperature: 100.0 °C

    >>> alpha = units.calculate_thermal_diffusivity(k=401, rho=8960, Cp=385)
    >>> print(f"Thermal diffusivity: {alpha:.2e} m^2/s")
    Thermal diffusivity: 1.16e-04 m^2/s
    """

    # Absolute zero in Celsius
    ABSOLUTE_ZERO_CELSIUS = -273.15

    def __init__(self):
        """Initialize ThermalUnits."""
        logger.debug("ThermalUnits initialized")

    # ==========================
    # Temperature Conversions
    # ==========================

    def kelvin_to_celsius(self, T_kelvin: Union[float, int]) -> float:
        """
        Convert temperature from Kelvin to Celsius.

        Physics:
        --------
        T[°C] = T[K] - 273.15

        Parameters
        ----------
        T_kelvin : float
            Temperature in Kelvin [K]

        Returns
        -------
        T_celsius : float
            Temperature in Celsius [°C]

        Raises
        ------
        ValueError
            If temperature is below absolute zero

        Examples
        --------
        >>> units = ThermalUnits()
        >>> units.kelvin_to_celsius(373.15)
        100.0
        >>> units.kelvin_to_celsius(0)  # Absolute zero
        -273.15
        """
        if T_kelvin < 0:
            raise ValueError(f"Temperature {T_kelvin} K is below absolute zero")

        return T_kelvin - 273.15

    def celsius_to_kelvin(self, T_celsius: Union[float, int]) -> float:
        """
        Convert temperature from Celsius to Kelvin.

        Physics:
        --------
        T[K] = T[°C] + 273.15

        Parameters
        ----------
        T_celsius : float
            Temperature in Celsius [°C]

        Returns
        -------
        T_kelvin : float
            Temperature in Kelvin [K]

        Raises
        ------
        ValueError
            If temperature is below absolute zero

        Examples
        --------
        >>> units = ThermalUnits()
        >>> units.celsius_to_kelvin(100.0)
        373.15
        >>> units.celsius_to_kelvin(20.0)
        293.15
        """
        if T_celsius < self.ABSOLUTE_ZERO_CELSIUS:
            raise ValueError(f"Temperature {T_celsius} °C is below absolute zero")

        return T_celsius + 273.15

    def kelvin_to_fahrenheit(self, T_kelvin: Union[float, int]) -> float:
        """
        Convert temperature from Kelvin to Fahrenheit.

        Physics:
        --------
        T[°F] = (T[K] - 273.15) × 9/5 + 32

        Parameters
        ----------
        T_kelvin : float
            Temperature in Kelvin [K]

        Returns
        -------
        T_fahrenheit : float
            Temperature in Fahrenheit [°F]

        Examples
        --------
        >>> units = ThermalUnits()
        >>> units.kelvin_to_fahrenheit(373.15)
        212.0
        >>> units.kelvin_to_fahrenheit(273.15)
        32.0
        """
        if T_kelvin < 0:
            raise ValueError(f"Temperature {T_kelvin} K is below absolute zero")

        T_celsius = T_kelvin - 273.15
        return T_celsius * 9.0/5.0 + 32.0

    def fahrenheit_to_kelvin(self, T_fahrenheit: Union[float, int]) -> float:
        """
        Convert temperature from Fahrenheit to Kelvin.

        Physics:
        --------
        T[K] = (T[°F] - 32) × 5/9 + 273.15

        Parameters
        ----------
        T_fahrenheit : float
            Temperature in Fahrenheit [°F]

        Returns
        -------
        T_kelvin : float
            Temperature in Kelvin [K]

        Examples
        --------
        >>> units = ThermalUnits()
        >>> units.fahrenheit_to_kelvin(212.0)
        373.15
        >>> units.fahrenheit_to_kelvin(32.0)
        273.15
        """
        T_celsius = (T_fahrenheit - 32.0) * 5.0/9.0
        if T_celsius < self.ABSOLUTE_ZERO_CELSIUS:
            raise ValueError(f"Temperature {T_fahrenheit} °F is below absolute zero")

        return T_celsius + 273.15

    # ==========================
    # Thermal Property Conversions
    # ==========================

    def convert_thermal_conductivity(
        self,
        k: float,
        from_unit: str,
        to_unit: str
    ) -> float:
        """
        Convert thermal conductivity between units.

        Supported units:
        - "W/m-K" (SI standard)
        - "W/cm-K"
        - "W/mm-K"
        - "cal/s-cm-K"

        Physics:
        --------
        Thermal conductivity κ relates heat flux to temperature gradient:
        q = -κ ∇T  (Fourier's Law)

        Parameters
        ----------
        k : float
            Thermal conductivity value
        from_unit : str
            Input unit
        to_unit : str
            Output unit

        Returns
        -------
        k_converted : float
            Thermal conductivity in target units

        Raises
        ------
        ValueError
            If k is negative or units are unsupported

        Examples
        --------
        >>> units = ThermalUnits()
        >>> k = units.convert_thermal_conductivity(401, "W/m-K", "W/cm-K")
        >>> print(f"{k:.2f} W/cm-K")
        4.01 W/cm-K
        """
        if k < 0:
            raise ValueError(f"Thermal conductivity cannot be negative: {k}")

        # Conversion factors to W/m-K (SI)
        to_SI = {
            "W/m-K": 1.0,
            "W/cm-K": 100.0,
            "W/mm-K": 1000.0,
            "cal/s-cm-K": 418.4  # 1 cal = 4.184 J, per s-cm-K
        }

        if from_unit not in to_SI:
            raise ValueError(f"Unsupported unit: {from_unit}")
        if to_unit not in to_SI:
            raise ValueError(f"Unsupported unit: {to_unit}")

        # Convert to SI, then to target unit
        k_SI = k * to_SI[from_unit]
        k_converted = k_SI / to_SI[to_unit]

        return k_converted

    def convert_specific_heat(
        self,
        Cp: float,
        from_unit: str,
        to_unit: str
    ) -> float:
        """
        Convert specific heat capacity between units.

        Supported units:
        - "J/kg-K" (SI standard)
        - "J/g-K"
        - "cal/g-K"
        - "kcal/kg-K"

        Physics:
        --------
        Specific heat C_p is the energy per unit mass needed to raise
        temperature by 1 K at constant pressure.

        Parameters
        ----------
        Cp : float
            Specific heat value
        from_unit : str
            Input unit
        to_unit : str
            Output unit

        Returns
        -------
        Cp_converted : float
            Specific heat in target units

        Examples
        --------
        >>> units = ThermalUnits()
        >>> Cp = units.convert_specific_heat(385, "J/kg-K", "J/g-K")
        >>> print(f"{Cp:.3f} J/g-K")
        0.385 J/g-K
        """
        if Cp < 0:
            raise ValueError(f"Specific heat cannot be negative: {Cp}")

        # Conversion factors to J/kg-K (SI)
        to_SI = {
            "J/kg-K": 1.0,
            "J/g-K": 1000.0,
            "cal/g-K": 4184.0,  # 1 cal = 4.184 J, per g-K
            "kcal/kg-K": 4184.0
        }

        if from_unit not in to_SI:
            raise ValueError(f"Unsupported unit: {from_unit}")
        if to_unit not in to_SI:
            raise ValueError(f"Unsupported unit: {to_unit}")

        Cp_SI = Cp * to_SI[from_unit]
        Cp_converted = Cp_SI / to_SI[to_unit]

        return Cp_converted

    # ==========================
    # Derived Property Calculations
    # ==========================

    def calculate_thermal_diffusivity(
        self,
        k: float,
        rho: float,
        Cp: float
    ) -> float:
        """
        Calculate thermal diffusivity from thermal conductivity, density,
        and specific heat.

        Physics:
        --------
        Thermal diffusivity α controls the rate of heat diffusion:
            α = k / (ρ × C_p)  [m^2/s]

        where:
        - k = thermal conductivity [W/m-K]
        - ρ = density [kg/m^3]
        - C_p = specific heat [J/kg-K]

        α appears in the heat equation:
            ∂T/∂t = α ∇²T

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
            If any input is non-positive

        Notes
        -----
        Typical values:
        - Metals: 10^-5 to 10^-4 m^2/s
        - Insulators: 10^-7 to 10^-6 m^2/s
        - Water: ~1.4×10^-7 m^2/s
        - Air: ~2.2×10^-5 m^2/s

        Examples
        --------
        >>> units = ThermalUnits()
        >>> # Copper properties
        >>> alpha = units.calculate_thermal_diffusivity(k=401, rho=8960, Cp=385)
        >>> print(f"Copper thermal diffusivity: {alpha:.2e} m^2/s")
        Copper thermal diffusivity: 1.16e-04 m^2/s
        """
        if k <= 0:
            raise ValueError(f"Thermal conductivity must be positive: {k}")
        if rho <= 0:
            raise ValueError(f"Density must be positive: {rho}")
        if Cp <= 0:
            raise ValueError(f"Specific heat must be positive: {Cp}")

        alpha = k / (rho * Cp)
        logger.debug(f"Calculated thermal diffusivity: {alpha:.2e} m^2/s")

        return alpha

    def validate_temperature(self, T: float, unit: str = "K") -> bool:
        """
        Validate that temperature is above absolute zero.

        Parameters
        ----------
        T : float
            Temperature value
        unit : str, optional
            Temperature unit ("K", "C", "F"). Default: "K"

        Returns
        -------
        is_valid : bool
            True if temperature is physically valid

        Raises
        ------
        ValueError
            If temperature is below absolute zero

        Examples
        --------
        >>> units = ThermalUnits()
        >>> units.validate_temperature(300, "K")
        True
        >>> units.validate_temperature(-300, "K")  # Raises ValueError
        ValueError: Temperature -300 K is below absolute zero
        """
        if unit == "K":
            if T < 0:
                raise ValueError(f"Temperature {T} K is below absolute zero")
        elif unit == "C":
            if T < self.ABSOLUTE_ZERO_CELSIUS:
                raise ValueError(f"Temperature {T} °C is below absolute zero")
        elif unit == "F":
            absolute_zero_F = -459.67
            if T < absolute_zero_F:
                raise ValueError(f"Temperature {T} °F is below absolute zero")
        else:
            raise ValueError(f"Unknown temperature unit: {unit}")

        return True


# Create a global instance for convenience
thermal_units = ThermalUnits()


logger.info("units module imported successfully")
