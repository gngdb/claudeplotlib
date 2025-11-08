"""
Example: Using claudeplotlib with pandas DataFrame.

This example demonstrates creating a plotting function for a pandas DataFrame.
"""

import pandas as pd
import numpy as np
from claudeplotlib import plot


def main():
    # Sample data - pandas DataFrame
    sample_df = pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=5),
        'temperature': [20, 22, 21, 23, 24],
        'humidity': [65, 70, 68, 72, 71],
    })

    # Generate a plotting function
    weather_plot = plot(
        prompt="Create a dual-axis plot with temperature as a line plot on the left axis "
               "and humidity as a bar plot on the right axis. Use date as the x-axis.",
        sample_data=sample_df,
    )

    # Generate some actual weather data
    print("\nCreating plot...")
    dates = pd.date_range('2024-01-01', periods=30)
    temps = 20 + 5 * np.sin(np.linspace(0, 2*np.pi, 30)) + np.random.normal(0, 1, 30)
    humidity = 70 + 10 * np.sin(np.linspace(0, 2*np.pi, 30) + 1) + np.random.normal(0, 2, 30)

    df = pd.DataFrame({
        'date': dates,
        'temperature': temps,
        'humidity': humidity,
    })

    fig = weather_plot(df)

    # Save the plot
    output_file = "output_pandas_example.png"
    fig.savefig(output_file, dpi=150, bbox_inches='tight')
    print(f"Plot saved to {output_file}")


if __name__ == "__main__":
    main()
