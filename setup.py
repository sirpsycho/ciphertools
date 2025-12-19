"""
Setup configuration for ciphertools
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read requirements from requirements.txt
requirements_path = Path(__file__).parent / 'requirements.txt'
with open(requirements_path) as f:
    install_requires = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name='ciphertools',
    version='0.1.0',
    description='A unified CLI for cryptanalysis and decoding tools',
    author='Your Name',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=install_requires,
    entry_points={
        'console_scripts': [
            'ciphertools=ciphertools:main',
        ],
    },
    python_requires='>=3.7',
)
