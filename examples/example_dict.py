"""
Example: Using claudeplotlib with dictionary data.

This example demonstrates how to create a plotting function for dict data,
where the keys become keyword arguments to the generated function.
"""

import numpy as np
from claudeplotlib import plot


def main():
    # Sample data - dict with numpy arrays
    sample_data = {
        'x': np.array([1, 2, 3]),
        'y': np.array([2, 4, 6]),
    }

    # Generate a plotting function
    my_plot = plot(
        prompt="Create a line plot of y vs x with markers, grid, and a title 'My Data'",
        sample_data=sample_data,
    )

    # Use the generated function with actual data
    print("\nCreating plot...")
    x_data = np.linspace(0, 10, 50)
    y_data = 2 * x_data + np.random.normal(0, 1, 50)

    fig = my_plot(x=x_data, y=y_data)

    # Save the plot
    output_file = "output_dict_example.png"
    fig.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Plot saved to {output_file}")


if __name__ == "__main__":
    main()
