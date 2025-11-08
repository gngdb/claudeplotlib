"""
Main plot factory function for generating plotting functions on the fly.
"""

import hashlib
import sys
from typing import Any, Callable, Optional, Dict
from .data_repr import describe_data, to_json_serializable
from .api import generate_plot_function_code, extract_function_signature


# Global cache for generated functions
_function_cache: Dict[str, Callable] = {}


def _is_notebook() -> bool:
    """Detect if running in a Jupyter notebook."""
    try:
        from IPython import get_ipython
        if get_ipython() is None:
            return False
        if 'IPKernelApp' in get_ipython().config:
            return True
    except (ImportError, AttributeError):
        pass
    return False


class StatusDisplay:
    """Handle status messages that update in place for both terminal and notebook."""

    def __init__(self, enabled: bool = True):
        self.enabled = enabled
        self.is_notebook = _is_notebook()
        self.display_handle = None

    def update(self, message: str):
        """Update the status message."""
        if not self.enabled:
            return

        if self.is_notebook:
            try:
                from IPython.display import display, update_display
                if self.display_handle is None:
                    self.display_handle = display(message, display_id=True)
                else:
                    update_display(message, display_id=self.display_handle.display_id)
            except ImportError:
                # Fallback to regular print
                print(message)
        else:
            # Terminal: use carriage return for same-line update
            print(f"\r{message}", end='', file=sys.stderr, flush=True)

    def clear(self):
        """Clear the status message."""
        if not self.enabled:
            return

        if self.is_notebook:
            try:
                from IPython.display import update_display
                if self.display_handle is not None:
                    update_display('', display_id=self.display_handle.display_id)
            except ImportError:
                pass
        else:
            # Terminal: clear the line
            print('\r' + ' ' * 80 + '\r', end='', file=sys.stderr, flush=True)


def plot(
    prompt: str,
    sample_data: Any,
    api_key: Optional[str] = None,
    use_cache: bool = True,
    verbose: bool = False,
) -> Callable:
    """
    Generate a matplotlib plotting function based on a natural language prompt.

    This function uses Claude AI to generate a custom plotting function that matches
    the structure of your data and your visualization requirements.

    Args:
        prompt: Natural language description of the plot you want to create
        sample_data: Sample data matching the structure that will be passed to the
                    generated function. Can be dict, list, numpy array, pandas DataFrame, etc.
        api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY environment variable)
        use_cache: Whether to cache generated functions (default: True)
        verbose: Print debug information including generated code (default: False)

    Returns:
        A callable function that takes data matching sample_data structure and returns
        a matplotlib figure object

    Raises:
        ValueError: If API key is missing or data type is unsupported
        RuntimeError: If code generation or execution fails

    Examples:
        >>> # Example with dict data
        >>> import numpy as np
        >>> sample = {'x': np.array([1, 2, 3]), 'y': np.array([4, 5, 6])}
        >>> my_plot = plot("Create a line plot of y vs x", sample)
        >>> fig = my_plot(x=np.array([1, 2, 3, 4]), y=np.array([2, 4, 6, 8]))
        >>> fig.savefig('output.png')

        >>> # Example with pandas DataFrame
        >>> import pandas as pd
        >>> df_sample = pd.DataFrame({'x': [1, 2, 3], 'y': [4, 5, 6]})
        >>> scatter_plot = plot("Create a scatter plot with trend line", df_sample)
        >>> fig = scatter_plot(pd.DataFrame({'x': [1, 2, 3, 4], 'y': [2, 4, 6, 8]}))
    """
    # Set up status display (enabled only if not verbose)
    status = StatusDisplay(enabled=not verbose)

    # Generate data description
    status.update("📊 Analyzing data structure...")
    data_description = describe_data(sample_data)
    signature_hint = extract_function_signature(sample_data)

    # Combine for full prompt that will be sent to API
    full_prompt = f"{prompt}\n\n{signature_hint}\n\n{data_description}"

    # Generate cache key by hashing the full prompt
    cache_key = hashlib.sha256(full_prompt.encode()).hexdigest()

    # Check cache if enabled
    if use_cache and cache_key in _function_cache:
        if verbose:
            print(f"[claudeplotlib] Using cached function for prompt hash: {cache_key[:16]}...")
        else:
            status.update("✓ Using cached function")
            status.clear()
        return _function_cache[cache_key]

    if verbose:
        print(f"[claudeplotlib] Generating new function...")
        print(f"[claudeplotlib] Data description:\n{data_description}\n")

    # Generate code using Claude API
    status.update("🤖 Generating plot function with Claude...")
    try:
        code = generate_plot_function_code(
            user_prompt=prompt,
            data_description=f"{signature_hint}\n\n{data_description}",
            api_key=api_key,
        )
    except Exception as e:
        status.clear()
        raise RuntimeError(f"Failed to generate plotting function: {str(e)}") from e

    if verbose:
        print(f"[claudeplotlib] Generated code:\n{code}\n")

    # Execute the code to create the function
    status.update("⚙️  Executing generated code...")
    try:
        # Create a namespace with necessary imports
        namespace = {
            'matplotlib': __import__('matplotlib'),
            'plt': __import__('matplotlib.pyplot'),
            'numpy': None,
            'np': None,
            'pd': None,
            'torch': None,
        }

        # Try to import optional dependencies
        try:
            import numpy as np
            namespace['numpy'] = np
            namespace['np'] = np
        except ImportError:
            pass

        try:
            import pandas as pd
            namespace['pd'] = pd
        except ImportError:
            pass

        try:
            import torch
            namespace['torch'] = torch
        except ImportError:
            pass

        # Execute the generated code
        exec(code, namespace)

        # Extract the function (should be named 'plot_function')
        if 'plot_function' not in namespace:
            raise RuntimeError(
                "Generated code does not define a 'plot_function'. "
                "This is likely an issue with the code generation."
            )

        plot_function = namespace['plot_function']

        # Validate it's callable
        if not callable(plot_function):
            raise RuntimeError("Generated 'plot_function' is not callable")

    except Exception as e:
        status.clear()
        raise RuntimeError(
            f"Failed to execute generated code: {str(e)}\n\n"
            f"Generated code was:\n{code}"
        ) from e

    # Cache the function if enabled
    if use_cache:
        _function_cache[cache_key] = plot_function
        if verbose:
            print(f"[claudeplotlib] Cached function with hash: {cache_key[:16]}...")

    status.update("✓ Plot function ready")
    status.clear()

    return plot_function


def clear_cache() -> None:
    """Clear the function cache."""
    global _function_cache
    _function_cache.clear()


def get_cache_size() -> int:
    """Get the number of cached functions."""
    return len(_function_cache)
