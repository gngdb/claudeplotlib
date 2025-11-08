"""
Example: Using claudeplotlib with numpy arrays.

This example demonstrates creating a plotting function for 2D numpy arrays
(e.g., images or heatmaps).
"""

import numpy as np
from claudeplotlib import plot


def main():
    # Sample data - 2D numpy array (like an image)
    sample_data = np.random.randn(10, 10)

    # Generate a plotting function for heatmaps
    heatmap_plot = plot(
        prompt="Create a heatmap visualization with a colorbar, using the 'viridis' colormap. Make sure the ticks make sense and are readable.",
        sample_data=sample_data,
    )

    # Generate actual data - a 2D Gaussian
    print("\nCreating plot...")
    x = np.linspace(-3, 3, 100)
    y = np.linspace(-3, 3, 100)
    X, Y = np.meshgrid(x, y)
    Z = np.exp(-(X**2 + Y**2) / 2)

    fig = heatmap_plot(Z)

    # Save the plot
    output_file = "output_numpy_example.png"
    fig.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Plot saved to {output_file}")


if __name__ == "__main__":
    main()
