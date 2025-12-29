"""
===============================================================================
SCRIPT: test_tmm.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Status:         Testing

Purpose:
--------
Test the TMM solver with known benchmarks to verify correctness.

Test Cases:
-----------
1. Single interface (air-glass): Check R matches Fresnel equations
2. Anti-reflection coating: Quarter-wave layer should minimize R
3. Gold film: High absorption in visible range

===============================================================================
"""

import numpy as np
import matplotlib.pyplot as plt
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.optics.tmm_solver import solve_tmm
from src.visualization.theme import apply_publication_style

# Apply publication style
apply_publication_style(latex=False, style='thesis')


def test_single_interface():
    """
    Test Case 1: Single air-glass interface at normal incidence.

    Expected: R = ((n1-n2)/(n1+n2))^2 = ((1-1.5)/(1+1.5))^2 = 0.04
    """
    print("\n" + "="*80)
    print("TEST 1: Single Air-Glass Interface")
    print("="*80)

    layer_stack = [
        {'n': 1.0, 'k': 0.0, 'd': 0},      # Air (semi-infinite)
        {'n': 1.5, 'k': 0.0, 'd': 0}       # Glass (semi-infinite)
    ]

    results = solve_tmm(
        layer_stack=layer_stack,
        wavelength=500e-9,  # 500 nm
        theta_inc=0.0,
        polarization='p'
    )

    # Analytical result
    n1, n2 = 1.0, 1.5
    R_analytical = ((n1 - n2) / (n1 + n2))**2

    print(f"Numerical R: {results['R']:.6f}")
    print(f"Analytical R: {R_analytical:.6f}")
    print(f"Error: {abs(results['R'] - R_analytical):.2e}")

    assert abs(results['R'] - R_analytical) < 1e-6, "Single interface test failed!"
    print("[PASS]")

    return results


def test_quarter_wave_ar_coating():
    """
    Test Case 2: Quarter-wave anti-reflection coating.

    For n_coating = sqrt(n_air * n_glass) = sqrt(1.0 * 1.5) ≈ 1.225
    and d = lambda / (4 * n_coating), should get R ≈ 0
    """
    print("\n" + "="*80)
    print("TEST 2: Quarter-Wave Anti-Reflection Coating")
    print("="*80)

    wavelength = 550e-9  # 550 nm (green light)
    n_coating = np.sqrt(1.0 * 1.5)  # Optimal AR coating index
    d_coating = wavelength / (4 * n_coating)  # Quarter-wave thickness

    layer_stack = [
        {'n': 1.0, 'k': 0.0, 'd': 0},              # Air
        {'n': n_coating, 'k': 0.0, 'd': d_coating}, # AR coating
        {'n': 1.5, 'k': 0.0, 'd': 0}               # Glass substrate
    ]

    results = solve_tmm(
        layer_stack=layer_stack,
        wavelength=wavelength,
        theta_inc=0.0,
        polarization='p'
    )

    print(f"Coating index: {n_coating:.4f}")
    print(f"Coating thickness: {d_coating*1e9:.2f} nm")
    print(f"Reflectance R: {results['R']:.6f}")
    print(f"Transmittance T: {results['T']:.6f}")

    # Should be very low reflectance (< 0.1%)
    assert results['R'] < 0.001, "AR coating test failed!"
    print("[PASS]")

    return results


def test_gold_absorption():
    """
    Test Case 3: Gold thin film absorption at 800 nm.

    Expected: High absorption in gold, low transmission.
    """
    print("\n" + "="*80)
    print("TEST 3: Gold Film Absorption")
    print("="*80)

    # Gold optical constants at 800 nm (approximately)
    wavelength = 800e-9
    n_gold = 0.14
    k_gold = 5.13
    d_gold = 50e-9  # 50 nm gold film

    layer_stack = [
        {'n': 1.0, 'k': 0.0, 'd': 0},                    # Air
        {'n': n_gold, 'k': k_gold, 'd': d_gold},        # Gold film
        {'n': 1.5, 'k': 0.0, 'd': 0}                    # Glass substrate
    ]

    results = solve_tmm(
        layer_stack=layer_stack,
        wavelength=wavelength,
        theta_inc=0.0,
        polarization='p'
    )

    print(f"Gold film thickness: {d_gold*1e9:.1f} nm")
    print(f"Reflectance R: {results['R']:.4f}")
    print(f"Transmittance T: {results['T']:.4f}")
    print(f"Absorptance A: {results['A']:.4f}")

    # Gold should be highly reflective with some absorption
    # 50 nm Au at 800 nm: expect R ~ 96%, T ~ 1-2%, A ~ 2-3%
    assert results['R'] > 0.9, "Gold should be highly reflective (R > 90%)"
    assert results['A'] > 0.01, "Gold should have measurable absorption (A > 1%)"
    assert abs((results['R'] + results['T'] + results['A']) - 1.0) < 1e-6, "Energy conservation violated"
    print("[PASS]")

    return results


def plot_gold_fields(results):
    """
    Plot electric field intensity and heat generation in gold film.
    """
    print("\n" + "="*80)
    print("VISUALIZATION: Electric Field and Heat Generation")
    print("="*80)

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)

    z_nm = results['z_grid'] * 1e9  # Convert to nm

    # Plot 1: Electric field intensity
    ax1.plot(z_nm, results['E_field_sq'], 'b-', linewidth=2)
    ax1.set_ylabel(r'$|E(z)|^2$ / $|E_0|^2$', fontsize=14)
    ax1.set_title('Electric Field Intensity in Gold Film', fontsize=16)
    ax1.grid(True, alpha=0.3)

    # Plot 2: Heat generation
    ax2.plot(z_nm, results['Q'], 'r-', linewidth=2)
    ax2.set_xlabel('Depth z [nm]', fontsize=14)
    ax2.set_ylabel(r'Q(z) [normalized]', fontsize=14)
    ax2.set_title('Volumetric Heat Generation', fontsize=16)
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()

    # Save figure
    output_dir = Path("test_results")
    output_dir.mkdir(exist_ok=True)
    filepath = output_dir / "gold_film_tmm_results.pdf"
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    print(f"Figure saved: {filepath}")

    plt.show()


def main():
    """
    Run all TMM tests.
    """
    print("="*80)
    print("TMM SOLVER VALIDATION TESTS")
    print("="*80)

    # Run tests
    test_single_interface()
    test_quarter_wave_ar_coating()
    results_gold = test_gold_absorption()

    # Visualize gold results
    plot_gold_fields(results_gold)

    print("\n" + "="*80)
    print("ALL TESTS PASSED")
    print("="*80)


if __name__ == "__main__":
    main()
