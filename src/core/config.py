"""
===============================================================================
MODULE: config.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Last Modified:  2025-12-28
Status:         Complete

Purpose:
--------
Configuration file loader supporting YAML and JSON formats.
Provides robust error handling and validation for experiment parameters.

Usage:
------
from src.core.config import load_config

config = load_config("experiment_config.yaml")
T_initial = config['simulation']['temperature']['initial']  # K

===============================================================================
"""

import json
import yaml
from pathlib import Path
from typing import Dict, Any, Union, Optional
from src.core.logging_setup import get_logger

logger = get_logger(__name__)


def load_config(filepath: Union[str, Path]) -> Dict[str, Any]:
    """
    Load configuration from YAML or JSON file.

    Automatically detects file format based on extension and returns
    a nested dictionary of configuration parameters. Provides clear
    error messages if file is not found or contains invalid syntax.

    Parameters
    ----------
    filepath : str or Path
        Path to configuration file (.yaml, .yml, or .json)

    Returns
    -------
    config : dict
        Nested dictionary containing configuration parameters

    Raises
    ------
    FileNotFoundError
        If the configuration file does not exist
    ValueError
        If the file format is unsupported or contains invalid syntax
    yaml.YAMLError
        If YAML file contains syntax errors
    json.JSONDecodeError
        If JSON file contains syntax errors

    Notes
    -----
    Supported formats:
    - YAML (.yaml, .yml) - Recommended for human-edited configs
    - JSON (.json) - Recommended for machine-generated configs

    YAML supports comments and is more readable, making it ideal for
    experiment configuration files where documentation is important.

    Examples
    --------
    >>> config = load_config("experiment_config.yaml")
    >>> print(config['metadata']['experiment_name'])
    'copper_thermal_decay'

    >>> # Access nested parameters
    >>> T0 = config['simulation']['temperature']['initial']
    >>> print(f"Initial temperature: {T0} K")
    Initial temperature: 373.15 K

    >>> # Check if parameter exists
    >>> if 'plotting' in config:
    ...     use_latex = config['plotting'].get('latex', False)
    """
    filepath = Path(filepath)

    # Check if file exists
    if not filepath.exists():
        error_msg = f"Configuration file not found: {filepath.absolute()}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)

    logger.info(f"Loading configuration from: {filepath.name}")

    # Determine file format from extension
    extension = filepath.suffix.lower()

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            if extension in ['.yaml', '.yml']:
                config = yaml.safe_load(f)
                logger.info("Configuration loaded successfully (YAML format)")
            elif extension == '.json':
                config = json.load(f)
                logger.info("Configuration loaded successfully (JSON format)")
            else:
                error_msg = (
                    f"Unsupported file format: {extension}. "
                    f"Supported formats: .yaml, .yml, .json"
                )
                logger.error(error_msg)
                raise ValueError(error_msg)

    except yaml.YAMLError as e:
        error_msg = f"YAML syntax error in {filepath.name}: {e}"
        logger.error(error_msg)
        raise yaml.YAMLError(error_msg)

    except json.JSONDecodeError as e:
        error_msg = f"JSON syntax error in {filepath.name}: {e}"
        logger.error(error_msg)
        raise json.JSONDecodeError(error_msg, e.doc, e.pos)

    # Validate that config is a dictionary
    if not isinstance(config, dict):
        error_msg = f"Configuration file must contain a dictionary, got {type(config)}"
        logger.error(error_msg)
        raise ValueError(error_msg)

    logger.debug(f"Loaded {len(config)} top-level configuration sections")

    return config


def save_config(config: Dict[str, Any], filepath: Union[str, Path], format: str = 'yaml') -> None:
    """
    Save configuration dictionary to YAML or JSON file.

    Useful for creating config snapshots or exporting modified configurations.

    Parameters
    ----------
    config : dict
        Configuration dictionary to save
    filepath : str or Path
        Output file path
    format : str, optional
        Output format: 'yaml' or 'json'. Default: 'yaml'

    Raises
    ------
    ValueError
        If format is not 'yaml' or 'json'

    Examples
    --------
    >>> config = {'simulation': {'temperature': {'initial': 373.15}}}
    >>> save_config(config, "backup_config.yaml")
    """
    filepath = Path(filepath)
    filepath.parent.mkdir(parents=True, exist_ok=True)

    logger.info(f"Saving configuration to: {filepath.name}")

    with open(filepath, 'w', encoding='utf-8') as f:
        if format == 'yaml':
            yaml.dump(config, f, default_flow_style=False, sort_keys=False, indent=2)
            logger.info("Configuration saved successfully (YAML format)")
        elif format == 'json':
            json.dump(config, f, indent=4)
            logger.info("Configuration saved successfully (JSON format)")
        else:
            error_msg = f"Unsupported format: {format}. Use 'yaml' or 'json'"
            logger.error(error_msg)
            raise ValueError(error_msg)


def get_nested_value(config: Dict[str, Any], keys: str, default: Any = None) -> Any:
    """
    Safely retrieve nested configuration values using dot notation.

    Provides a convenient way to access deeply nested parameters with
    a default fallback if the key doesn't exist.

    Parameters
    ----------
    config : dict
        Configuration dictionary
    keys : str
        Dot-separated key path (e.g., "simulation.temperature.initial")
    default : Any, optional
        Default value to return if key path doesn't exist. Default: None

    Returns
    -------
    value : Any
        Value at the specified key path, or default if not found

    Examples
    --------
    >>> config = {'simulation': {'temperature': {'initial': 373.15}}}
    >>> T0 = get_nested_value(config, 'simulation.temperature.initial')
    >>> print(T0)
    373.15

    >>> # With default value
    >>> timestep = get_nested_value(config, 'simulation.time.timestep', default=1.0)
    >>> print(timestep)  # Returns 1.0 if key doesn't exist
    1.0
    """
    try:
        value = config
        for key in keys.split('.'):
            value = value[key]
        return value
    except (KeyError, TypeError):
        logger.debug(f"Key path '{keys}' not found, using default: {default}")
        return default


def validate_required_keys(config: Dict[str, Any], required_keys: list) -> None:
    """
    Validate that required configuration keys are present.

    Raises a ValueError with a clear message listing all missing keys.

    Parameters
    ----------
    config : dict
        Configuration dictionary to validate
    required_keys : list of str
        List of required key paths in dot notation

    Raises
    ------
    ValueError
        If any required keys are missing

    Examples
    --------
    >>> config = {'metadata': {'experiment_name': 'test'}}
    >>> required = ['metadata.experiment_name', 'metadata.operator']
    >>> validate_required_keys(config, required)  # Raises ValueError
    ValueError: Missing required configuration keys: metadata.operator
    """
    missing_keys = []
    for key_path in required_keys:
        if get_nested_value(config, key_path) is None:
            missing_keys.append(key_path)

    if missing_keys:
        error_msg = f"Missing required configuration keys: {', '.join(missing_keys)}"
        logger.error(error_msg)
        raise ValueError(error_msg)

    logger.info("All required configuration keys present")


def merge_configs(base_config: Dict[str, Any], override_config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge two configuration dictionaries, with override_config taking precedence.

    Performs a deep merge, useful for combining base configurations with
    experiment-specific overrides.

    Parameters
    ----------
    base_config : dict
        Base configuration dictionary
    override_config : dict
        Configuration dictionary with override values

    Returns
    -------
    merged_config : dict
        Merged configuration dictionary

    Notes
    -----
    The merge is recursive for nested dictionaries. Lists and primitive
    types are replaced entirely, not merged.

    Examples
    --------
    >>> base = {'simulation': {'temperature': {'initial': 300, 'ambient': 293}}}
    >>> override = {'simulation': {'temperature': {'initial': 373}}}
    >>> merged = merge_configs(base, override)
    >>> print(merged['simulation']['temperature'])
    {'initial': 373, 'ambient': 293}
    """
    result = base_config.copy()

    for key, value in override_config.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_configs(result[key], value)
        else:
            result[key] = value

    logger.debug("Configurations merged successfully")
    return result


logger.info("config module imported successfully")
