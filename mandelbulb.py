#!/bin/env python

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from numba import njit, prange
import warnings
warnings.filterwarnings('ignore')
import nrrd
import tifffile
import argparse

@njit(parallel=True)
def mandelbulb_point(x, y, z, power=8, max_iter=20, escape_radius=2.0):
    """
    Calculate if a point (x, y, z) is in the mandelbulb set.
    
    The mandelbulb is computed using the formula:
    z_n+1 = z_n^power + c
    
    Where z and c are 3D points represented in spherical coordinates
    and raised to a power using the triplex number system.
    
    Parameters:
    - x, y, z: coordinates of the point to test
    - power: the power used in the mandelbulb formula (typically 8)
    - max_iter: maximum number of iterations
    - escape_radius: radius beyond which we consider the point escaped
    
    Returns:
    - iteration count (0 = definitely in set, max_iter = definitely escaped)
    """
    # Initialize
    zx, zy, zz = 0.0, 0.0, 0.0
    cx, cy, cz = x, y, z
    
    for i in prange(max_iter):
        # Calculate magnitude
        r = np.sqrt(zx*zx + zy*zy + zz*zz)
        
        # Check escape condition
        if r > escape_radius:
            return i
            
        # Convert to spherical coordinates
        theta = np.arctan2(np.sqrt(zx*zx + zy*zy), zz)
        phi = np.arctan2(zy, zx)
        
        # Raise to power using triplex multiplication
        r_power = r**power
        theta_power = theta * power
        phi_power = phi * power
        
        # Convert back to cartesian and add c
        zx = r_power * np.sin(theta_power) * np.cos(phi_power) + cx
        zy = r_power * np.sin(theta_power) * np.sin(phi_power) + cy
        zz = r_power * np.cos(theta_power) + cz
        
    return max_iter

def generate_mandelbulb(resolution=50, bounds=(-2, 2), power=8, max_iter=20):
    """
    Generate a 3D mandelbulb fractal.
    
    Parameters:
    - resolution: number of points along each axis
    - bounds: tuple (min, max) defining the coordinate bounds
    - power: the power used in the mandelbulb formula
    - max_iter: maximum iterations for escape calculation
    
    Returns:
    - X, Y, Z: coordinate arrays
    - mandelbulb: 3D array with iteration counts
    """
    print(f"Generating mandelbulb with resolution {resolution}x{resolution}x{resolution}")
    print(f"Power: {power}, Max iterations: {max_iter}")
    
    # Create coordinate arrays
    coords = np.linspace(bounds[0], bounds[1], resolution)
    X, Y, Z = np.meshgrid(coords, coords, coords, indexing='ij')
    
    # Initialize result array
    mandelbulb = np.zeros((resolution, resolution, resolution))
    
    # Calculate mandelbulb for each point
    total_points = resolution ** 3
    processed = 0
    
    for i in prange(resolution):
        for j in prange(resolution):
            for k in prange(resolution):
                mandelbulb[i, j, k] = mandelbulb_point(
                    X[i, j, k], Y[i, j, k], Z[i, j, k], 
                    power, max_iter
                )
                processed += 1
                
        # Progress indicator
        if (i + 1) % 10 == 0:
            print(f"Progress: {((i + 1) * resolution * resolution / total_points * 100):.1f}%")
    
    print("Mandelbulb generation complete!")
    return X, Y, Z, mandelbulb


def main():
    # Set up argument parser
    parser = argparse.ArgumentParser(description='Generate a 3D Mandelbulb fractal.')
    parser.add_argument('-r', '--resolution', type=int, default=500,
                        help='Resolution along each axis (default: 500)')
    parser.add_argument('-b', '--bounds', type=float, nargs=2, default=[-2.0, 2.0],
                        metavar=('MIN', 'MAX'),
                        help='Coordinate bounds as MIN MAX (default: -2.0 2.0)')
    parser.add_argument('-p', '--power', type=int, default=8,
                        help='Power used in mandelbulb formula (default: 8)')
    parser.add_argument('-m', '--max-iter', type=int, default=192,
                        help='Maximum iterations for escape calculation (default: 192)')
    
    args = parser.parse_args()
    
    # Generate the mandelbulb
    print("Generating Mandelbulb...")
    X, Y, Z, mandelbulb = generate_mandelbulb(
        resolution=args.resolution, 
        bounds=tuple(args.bounds), 
        power=args.power, 
        max_iter=args.max_iter
    )

    # Save the volume as a TIFF stack with formatted filename
    tiff_filename = f"mandelbulb_{args.resolution}_{args.power}_{args.max_iter}.tiff"
    tifffile.imwrite(tiff_filename, mandelbulb.astype(np.uint16))
    print(f"Saved mandelbulb volume to {tiff_filename}")

if __name__ == "__main__":
    main()
