"""
Setup configuration module for the comp-takehome-exercise package.

This module defines the package metadata, dependencies, and entry points
for the comp-takehome-exercise project, which is a Python implementation
of a coding evaluation exercise.
"""

from setuptools import setup, find_packages

setup(
    # Package name for distribution
    name="comp-takehome-exercise",
    # Semantic versioning - major.minor.patch
    version="1.0.0",
    # Short description of the package
    description="Comp In-Office Coding Evaluation - Python Implementation",
    # Project URL
    url="https://comp.io",
    # Automatically find all packages in the project
    packages=find_packages(),
    # Minimum Python version required
    python_requires=">=3.8",
    # Core dependencies required for the package to run
    install_requires=[],
    # Optional dependencies for development and testing
    extras_require={
        "dev": [
            "pytest>=7.0.0",
        ]
    },
    # Command-line scripts that will be installed with the package
    entry_points={
        "console_scripts": [
            # Creates a 'comp-calendar' command that runs the main function from io_comp.app module
            "comp-calendar=io_comp.app:main",
        ],
    },
)