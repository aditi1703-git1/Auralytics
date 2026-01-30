"""
Auralytics Setup Script
Install the package and dependencies
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

# Read requirements
requirements_file = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_file.exists():
    with open(requirements_file) as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith("#")]

setup(
    name="auralytics",
    version="1.0.0",
    description="Modular AI Forensic Audio Analyst",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="IBM Hackathon Team",
    author_email="team@example.com",
    url="https://github.com/yourusername/auralytics",
    packages=find_packages(),
    install_requires=requirements,
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Legal Industry",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Multimedia :: Sound/Audio :: Analysis",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    keywords="forensic audio analysis speaker-verification tampering-detection transcription",
    entry_points={
        "console_scripts": [
            "auralytics=main:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)

