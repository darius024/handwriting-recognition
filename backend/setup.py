"""
Setup script for the Handwriting Recognition ML Backend.
"""

from setuptools import setup, find_packages

setup(
    name="handwriting-recognition",
    version="1.0.0",
    description="Machine learning backend for handwriting recognition",
    author="HandwritingML Contributors",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "tensorflow>=2.10.0",
        "numpy>=1.21.0",
        "opencv-python>=4.5.0",
        "scikit-learn>=1.0.0",
        "matplotlib>=3.5.0",
        "pandas>=1.3.0",
        "pyyaml>=6.0.0",
        "tqdm>=4.62.0",
    ],
    extras_require={
        "dev": [
            "jupyter>=1.0.0",
            "ipykernel>=6.0.0",
            "pytest>=7.0.0",
        ],
        "api": [
            "flask>=2.0.0",
            "flask-cors>=3.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "train-handwriting=src.train:main",
        ],
    },
)
