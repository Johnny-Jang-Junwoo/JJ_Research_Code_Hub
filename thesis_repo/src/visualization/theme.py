"""
===============================================================================
MODULE: theme.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Last Modified:  2025-12-28
Status:         Complete

Purpose:
--------
Publication-quality matplotlib configuration with LaTeX support.
Provides consistent styling for thesis figures.

Usage:
------
from src.visualization.theme import apply_publication_style

apply_publication_style(latex=True, style='thesis')
# Now all plots use publication settings
===============================================================================
"""

import matplotlib.pyplot as plt
from matplotlib import rc
from src.core.logging_setup import get_logger

logger = get_logger(__name__)


def apply_publication_style(latex: bool = True, style: str = 'thesis') -> None:
    """
    Apply publication-quality matplotlib style settings.

    Configures matplotlib rcParams for professional-looking figures suitable
    for academic publications. Includes LaTeX rendering for mathematical notation.

    Parameters
    ----------
    latex : bool, optional
        Enable LaTeX rendering for text. Requires LaTeX installation.
        If False, uses matplotlib's mathtext engine. Default: True
    style : str, optional
        Style preset: 'thesis', 'journal', or 'presentation'.
        Default: 'thesis'

    Notes
    -----
    Style specifications:
    - 'thesis': Single-column width, readable fonts
    - 'journal': Double-column width, smaller fonts
    - 'presentation': Large fonts for slides

    Common LaTeX symbols in thermal physics:
    - κ (kappa): Thermal conductivity
    - α (alpha): Thermal diffusivity
    - ρ (rho): Density
    - ∇ (nabla): Gradient operator

    Examples
    --------
    >>> from src.visualization.theme import apply_publication_style
    >>> apply_publication_style(latex=True, style='thesis')
    >>> fig, ax = plt.subplots()
    >>> ax.set_xlabel(r'$T$ [K]')  # LaTeX-rendered temperature
    >>> ax.set_ylabel(r'$\kappa$ [W/m-K]')  # Thermal conductivity
    """
    logger.info(f"Applying publication style: {style} (LaTeX: {latex})")

    # Figure size presets (inches)
    figure_sizes = {
        'thesis': (6, 4),        # Single column
        'journal': (3.5, 2.5),   # Double column
        'presentation': (10, 6)   # Slides
    }

    # Font size presets
    font_sizes = {
        'thesis': {'small': 10, 'medium': 12, 'large': 14},
        'journal': {'small': 8, 'medium': 9, 'large': 10},
        'presentation': {'small': 14, 'medium': 16, 'large': 18}
    }

    if style not in figure_sizes:
        logger.warning(f"Unknown style '{style}', using 'thesis'")
        style = 'thesis'

    figsize = figure_sizes[style]
    fonts = font_sizes[style]

    # Base configuration
    plt.rcParams.update({
        # Figure
        'figure.figsize': figsize,
        'figure.dpi': 100,
        'savefig.dpi': 300,
        'savefig.bbox': 'tight',
        'savefig.pad_inches': 0.1,

        # Font sizes
        'font.size': fonts['medium'],
        'axes.labelsize': fonts['large'],
        'axes.titlesize': fonts['large'],
        'xtick.labelsize': fonts['small'],
        'ytick.labelsize': fonts['small'],
        'legend.fontsize': fonts['small'],

        # Line widths
        'axes.linewidth': 1.0,
        'grid.linewidth': 0.5,
        'lines.linewidth': 2.0,
        'lines.markersize': 6,

        # Colors (colorblind-friendly palette)
        'axes.prop_cycle': plt.cycler('color', [
            '#0173B2',  # Blue
            '#DE8F05',  # Orange
            '#029E73',  # Green
            '#CC78BC',  # Purple
            '#CA9161',  # Brown
            '#949494',  # Gray
            '#ECE133',  # Yellow
            '#56B4E9',  # Sky blue
        ]),

        # Grid
        'axes.grid': True,
        'grid.alpha': 0.3,
        'grid.linestyle': '--',

        # Legend
        'legend.frameon': True,
        'legend.framealpha': 0.8,
        'legend.fancybox': False,
        'legend.edgecolor': 'gray',

        # Axes
        'axes.spines.top': False,
        'axes.spines.right': False,
    })

    # LaTeX configuration
    if latex:
        try:
            plt.rcParams.update({
                'text.usetex': True,
                'text.latex.preamble': r'\usepackage{amsmath} \usepackage{siunitx}',
                'font.family': 'serif',
                'font.serif': ['Computer Modern Roman'],
            })
            logger.info("LaTeX rendering enabled")
        except Exception as e:
            logger.warning(f"LaTeX rendering failed: {e}. Using mathtext instead.")
            plt.rcParams.update({
                'text.usetex': False,
                'font.family': 'sans-serif',
                'font.sans-serif': ['DejaVu Sans'],
            })
    else:
        plt.rcParams.update({
            'text.usetex': False,
            'font.family': 'sans-serif',
            'font.sans-serif': ['DejaVu Sans'],
            'mathtext.fontset': 'dejavusans',
        })
        logger.info("Using mathtext rendering (no LaTeX)")

    logger.info("Publication style applied successfully")


def reset_style() -> None:
    """
    Reset matplotlib to default settings.

    Examples
    --------
    >>> reset_style()
    """
    plt.rcdefaults()
    logger.info("Matplotlib style reset to defaults")


logger.info("theme module imported successfully")
