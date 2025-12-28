"""
===============================================================================
MODULE: metadata.py
===============================================================================
Author:         Junwoo (Johnny) Jang
Date Created:   2025-12-28
Last Modified:  2025-12-28
Status:         Complete

Purpose:
--------
Automatic metadata tracking system for experiment reproducibility.
Captures system information, package versions, git state, and user-defined
parameters/results.

Usage:
------
from src.core.metadata import MetadataTracker

tracker = MetadataTracker(experiment_dir="01_experiments/test")
tracker.start()

tracker.add_parameter("T_initial", 373.15, "K")
tracker.add_result("final_temp", 295.3, "K")

tracker.save()  # Saves to metadata/run_YYYYMMDD_HHMMSS.json

===============================================================================
"""

import json
import platform
import sys
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, Union
import uuid

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

from src.core.logging_setup import get_logger

logger = get_logger(__name__)


class MetadataTracker:
    """
    Tracks and saves experiment metadata for reproducibility.

    This class automatically captures system information (Python version,
    OS, hardware), package versions, git commit hash, and timestamps.
    Users can explicitly add experimental parameters and results with units.

    Attributes
    ----------
    experiment_dir : Path
        Root directory for the experiment
    metadata : dict
        Dictionary containing all metadata
    start_time : datetime
        Experiment start timestamp
    run_id : str
        Unique identifier for this run

    Methods
    -------
    start()
        Initialize tracking and capture start time and system info
    add_parameter(name, value, unit)
        Add an experimental parameter with units
    add_result(name, value, unit)
        Add an experimental result with units
    save(filename)
        Save metadata to JSON file

    Examples
    --------
    >>> tracker = MetadataTracker("01_experiments/2025-01-15_test")
    >>> tracker.start()
    >>> tracker.add_parameter("thermal_conductivity", 401.0, "W/m-K")
    >>> tracker.add_parameter("sample_length", 0.05, "m")
    >>> tracker.add_result("relaxation_time", 15.2, "s")
    >>> tracker.save()
    """

    def __init__(self, experiment_dir: Union[str, Path]):
        """
        Initialize metadata tracker.

        Parameters
        ----------
        experiment_dir : str or Path
            Root directory for the experiment (e.g., "01_experiments/2025-01-15_test")
        """
        self.experiment_dir = Path(experiment_dir)
        self.metadata: Dict[str, Any] = {}
        self.start_time: Optional[datetime] = None
        self.run_id: str = ""

        logger.info(f"MetadataTracker initialized for: {self.experiment_dir.name}")

    def start(self) -> None:
        """
        Begin tracking metadata.

        Captures:
        - Unique run ID (timestamp + random hex)
        - Start timestamp
        - System information (OS, Python version, CPU, RAM)
        - Installed package versions
        - Git commit hash (if in a git repository)

        Call this at the beginning of your experiment script.
        """
        self.start_time = datetime.now()

        # Generate unique run ID
        timestamp = self.start_time.strftime("%Y%m%d_%H%M%S")
        random_hex = uuid.uuid4().hex[:6]
        self.run_id = f"{timestamp}_{random_hex}"

        logger.info(f"Starting metadata tracking. Run ID: {self.run_id}")

        # Initialize metadata structure
        self.metadata = {
            "run_id": self.run_id,
            "experiment_directory": str(self.experiment_dir.absolute()),
            "start_time": self.start_time.isoformat(),
            "end_time": None,
            "duration_seconds": None,
            "system": self._capture_system_info(),
            "packages": self._capture_package_versions(),
            "git": self._capture_git_info(),
            "parameters": {},
            "results": {}
        }

        logger.info("System and environment metadata captured")

    def _capture_system_info(self) -> Dict[str, Any]:
        """Capture system information."""
        system_info = {
            "python_version": sys.version.split()[0],
            "python_executable": sys.executable,
            "platform": platform.platform(),
            "system": platform.system(),
            "processor": platform.processor(),
            "architecture": platform.machine()
        }

        if PSUTIL_AVAILABLE:
            try:
                system_info["cpu_count"] = psutil.cpu_count(logical=True)
                system_info["ram_gb"] = round(psutil.virtual_memory().total / (1024**3), 2)
            except Exception as e:
                logger.warning(f"Could not capture hardware info: {e}")
        else:
            logger.debug("psutil not available, skipping hardware detection")

        return system_info

    def _capture_package_versions(self) -> Dict[str, str]:
        """Capture versions of key scientific packages."""
        packages = {}

        # List of common scientific packages to check
        package_names = [
            'numpy', 'scipy', 'matplotlib', 'pandas',
            'h5py', 'yaml', 'pyyaml'
        ]

        for package_name in package_names:
            try:
                module = __import__(package_name)
                version = getattr(module, '__version__', 'unknown')
                packages[package_name] = version
            except ImportError:
                pass  # Package not installed, skip it

        logger.debug(f"Captured {len(packages)} package versions")
        return packages

    def _capture_git_info(self) -> Dict[str, Optional[str]]:
        """Capture git repository information."""
        git_info = {
            "commit_hash": None,
            "branch": None,
            "is_dirty": None,
            "remote_url": None
        }

        try:
            # Get commit hash
            result = subprocess.run(
                ['git', 'rev-parse', 'HEAD'],
                capture_output=True,
                text=True,
                timeout=5,
                cwd=self.experiment_dir
            )
            if result.returncode == 0:
                git_info["commit_hash"] = result.stdout.strip()[:8]  # Short hash

            # Get branch name
            result = subprocess.run(
                ['git', 'rev-parse', '--abbrev-ref', 'HEAD'],
                capture_output=True,
                text=True,
                timeout=5,
                cwd=self.experiment_dir
            )
            if result.returncode == 0:
                git_info["branch"] = result.stdout.strip()

            # Check if repository is dirty (uncommitted changes)
            result = subprocess.run(
                ['git', 'status', '--porcelain'],
                capture_output=True,
                text=True,
                timeout=5,
                cwd=self.experiment_dir
            )
            if result.returncode == 0:
                git_info["is_dirty"] = len(result.stdout.strip()) > 0

            # Get remote URL
            result = subprocess.run(
                ['git', 'config', '--get', 'remote.origin.url'],
                capture_output=True,
                text=True,
                timeout=5,
                cwd=self.experiment_dir
            )
            if result.returncode == 0:
                git_info["remote_url"] = result.stdout.strip()

            if git_info["commit_hash"]:
                logger.info(f"Git commit: {git_info['commit_hash']} (branch: {git_info['branch']})")
                if git_info["is_dirty"]:
                    logger.warning("Git repository has uncommitted changes!")

        except (subprocess.TimeoutExpired, FileNotFoundError, Exception) as e:
            logger.debug(f"Git info not available: {e}")

        return git_info

    def add_parameter(self, name: str, value: Any, unit: Optional[str] = None) -> None:
        """
        Add an experimental parameter with optional unit.

        Parameters should be input values that define the experiment
        (e.g., initial temperature, material properties, timestep).

        Parameters
        ----------
        name : str
            Parameter name (descriptive, use underscores)
        value : Any
            Parameter value (numeric, string, list, etc.)
        unit : str, optional
            Physical unit (e.g., "K", "W/m-K", "m/s"). Default: None

        Examples
        --------
        >>> tracker.add_parameter("initial_temperature", 373.15, "K")
        >>> tracker.add_parameter("thermal_conductivity", 401.0, "W/m-K")
        >>> tracker.add_parameter("material_name", "copper")  # No unit
        """
        if self.start_time is None:
            logger.error("Must call start() before adding parameters")
            raise RuntimeError("MetadataTracker not started. Call start() first.")

        param_entry = {"value": value}
        if unit is not None:
            param_entry["unit"] = unit

        self.metadata["parameters"][name] = param_entry
        logger.debug(f"Added parameter: {name} = {value} {unit if unit else ''}")

    def add_result(self, name: str, value: Any, unit: Optional[str] = None) -> None:
        """
        Add an experimental result with optional unit.

        Results are output values computed or measured during the experiment
        (e.g., final temperature, fitted parameters, calculated thermal diffusivity).

        Parameters
        ----------
        name : str
            Result name (descriptive, use underscores)
        value : Any
            Result value (numeric, string, list, etc.)
        unit : str, optional
            Physical unit (e.g., "K", "m^2/s", "s"). Default: None

        Examples
        --------
        >>> tracker.add_result("final_temperature", 295.3, "K")
        >>> tracker.add_result("thermal_diffusivity", 1.16e-4, "m^2/s")
        >>> tracker.add_result("relaxation_time", 15.2, "s")
        """
        if self.start_time is None:
            logger.error("Must call start() before adding results")
            raise RuntimeError("MetadataTracker not started. Call start() first.")

        result_entry = {"value": value}
        if unit is not None:
            result_entry["unit"] = unit

        self.metadata["results"][name] = result_entry
        logger.debug(f"Added result: {name} = {value} {unit if unit else ''}")

    def save(self, filename: Optional[str] = None) -> Path:
        """
        Save metadata to JSON file.

        Automatically creates the metadata directory if it doesn't exist
        and generates a timestamped filename if not provided.

        Parameters
        ----------
        filename : str, optional
            Custom filename for metadata file. If None, auto-generates
            as "run_YYYYMMDD_HHMMSS.json". Default: None

        Returns
        -------
        filepath : Path
            Path to the saved metadata file

        Examples
        --------
        >>> tracker.save()  # Auto-generates filename
        >>> tracker.save("custom_metadata.json")  # Custom filename
        """
        if self.start_time is None:
            logger.error("Must call start() before saving metadata")
            raise RuntimeError("MetadataTracker not started. Call start() first.")

        # Calculate duration
        end_time = datetime.now()
        duration = (end_time - self.start_time).total_seconds()

        self.metadata["end_time"] = end_time.isoformat()
        self.metadata["duration_seconds"] = round(duration, 2)

        # Create metadata directory
        metadata_dir = self.experiment_dir / "metadata"
        metadata_dir.mkdir(parents=True, exist_ok=True)

        # Generate filename if not provided
        if filename is None:
            timestamp = self.start_time.strftime("%Y%m%d_%H%M%S")
            filename = f"run_{timestamp}.json"

        filepath = metadata_dir / filename

        # Save metadata as JSON
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, indent=4, default=str)

        logger.info(f"Metadata saved to: {filepath.absolute()}")
        logger.info(f"Experiment duration: {duration:.2f} seconds")

        return filepath

    def __repr__(self) -> str:
        """String representation of MetadataTracker."""
        if self.start_time:
            return f"MetadataTracker(run_id='{self.run_id}', params={len(self.metadata['parameters'])}, results={len(self.metadata['results'])})"
        else:
            return f"MetadataTracker(not started)"


logger.info("metadata module imported successfully")
