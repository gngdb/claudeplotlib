"""
claudeplotlib - A simple plotting library powered by Claude AI.

This library provides a single function interface `plot` that generates
matplotlib plotting functions on the fly using Claude AI.
"""

from .plot import plot, clear_cache, get_cache_size

__version__ = "0.1.0"
__all__ = ["plot", "clear_cache", "get_cache_size"]
