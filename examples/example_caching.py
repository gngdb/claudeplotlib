"""
Example: Demonstrating caching behavior in claudeplotlib.

This example shows how the library caches generated functions to avoid
redundant API calls for the same prompt.
"""

import numpy as np
import time
from claudeplotlib import plot, clear_cache, get_cache_size


def main():
    print("=== Caching Demo ===\n")

    # Sample data
    sample_data = {'x': np.array([1, 2, 3]), 'y': np.array([4, 5, 6])}
    prompt = "Create a scatter plot with a linear regression line"

    # First call - should generate and cache
    print("First call (will generate new function):")
    start = time.time()
    plot1 = plot(prompt, sample_data)  # Using default status display
    elapsed1 = time.time() - start
    print(f"Time elapsed: {elapsed1:.2f}s")
    print(f"Cache size: {get_cache_size()}\n")

    # Second call with same prompt - should use cache
    print("Second call with identical prompt (should use cache):")
    start = time.time()
    plot2 = plot(prompt, sample_data)
    elapsed2 = time.time() - start
    print(f"Time elapsed: {elapsed2:.2f}s")
    print(f"Cache size: {get_cache_size()}")
    print(f"Speedup: {elapsed1/elapsed2:.1f}x faster!\n")

    # Verify they're the same function
    assert plot1 is plot2, "Should return same cached function"
    print("✓ Confirmed: Same function object returned\n")

    # Clear cache
    print("Clearing cache...")
    clear_cache()
    print(f"Cache size after clear: {get_cache_size()}\n")

    # Third call after clearing cache
    print("Third call after cache clear (will generate again):")
    start = time.time()
    plot3 = plot(prompt, sample_data)
    elapsed3 = time.time() - start
    print(f"Time elapsed: {elapsed3:.2f}s")
    print(f"Cache size: {get_cache_size()}\n")

    # Test with different prompt
    print("Fourth call with different prompt:")
    different_prompt = "Create a bar chart"
    start = time.time()
    plot4 = plot(different_prompt, sample_data)
    elapsed4 = time.time() - start
    print(f"Time elapsed: {elapsed4:.2f}s")
    print(f"Cache size: {get_cache_size()}\n")

    # Demo verbose mode
    print("Demo verbose mode (shows generated code):")
    plot5 = plot("Create a simple scatter plot", sample_data, verbose=True)


if __name__ == "__main__":
    main()
