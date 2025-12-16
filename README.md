# Mandelbulb

A Python project for generating Mandelbulb fractals.

## Description

This project generates 3D Mandelbulb fractals.

## Installation

This does not work on Linux, not sure why. This project needs numba (and numpy), and tifffile. That's about it, you can do it by hand.

```bash
# Create and activate conda environment
conda env create -f mandelbulb.yml
conda activate mandelbulb
```

## Usage

```python
# Run the main script
python mandelbulb.py
```

You can also explore the Jupyter notebook:
```bash
jupyter notebook Mandelbulb.ipynb
```

## Features

- 3D Mandelbulb fractal generation
- Interactive Jupyter notebook interface

## Requirements

See `mandelbulb.yml` for full dependency list. But basically, tifffile for saving, numpy and numba for volumes and computations.

## Author

Hollister Herhold. GitHub Copilot was used extensively to get this going.

