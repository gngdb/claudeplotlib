# claudeplotlib

A simple, powerful plotting library that uses Claude AI to generate matplotlib plotting functions on the fly from natural language descriptions.

## Overview

`claudeplotlib` provides a single function interface: `plot()`. Instead of learning complex plotting APIs, just describe what you want in plain English, provide sample data, and get a custom plotting function that matches your data structure.

## Features

- **Natural Language Interface**: Describe your plot in plain English
- **Smart Data Handling**: Automatically understands dicts, lists, numpy arrays, pandas DataFrames, and PyTorch tensors
- **Type-Safe Function Generation**: Generated functions match your data structure
  - Dict keys become keyword arguments
  - DataFrames, arrays, and other types get appropriate signatures
- **Intelligent Caching**: Reuses generated functions for identical prompts (hash-based)
- **Matplotlib Integration**: Returns standard matplotlib figure objects for full control

## Installation

```bash
# Basic installation
pip install -e .

# With optional dependencies for pandas, numpy, and PyTorch support
pip install -e ".[all]"

# Development installation
pip install -e ".[dev]"
```

## Prerequisites

You need an Anthropic API key to use this library. Get one at https://console.anthropic.com/

Set your API key as an environment variable:

```bash
export ANTHROPIC_API_KEY='your-api-key-here'
```

Or pass it directly to the `plot()` function:

```python
my_plot = plot(prompt, sample_data, api_key='your-api-key-here')
```

## Quick Start

### Example 1: Dict Data

```python
import numpy as np
from claudeplotlib import plot

# Define sample data structure
sample = {'x': np.array([1, 2, 3]), 'y': np.array([4, 5, 6])}

# Generate a plotting function
my_plot = plot("Create a line plot of y vs x with markers", sample)

# Use it with actual data
fig = my_plot(x=np.linspace(0, 10, 100), y=np.sin(np.linspace(0, 10, 100)))
fig.savefig('output.png')
```

### Example 2: Pandas DataFrame

```python
import pandas as pd
from claudeplotlib import plot

# Sample DataFrame
sample_df = pd.DataFrame({
    'date': pd.date_range('2024-01-01', periods=5),
    'sales': [100, 150, 120, 200, 180]
})

# Generate plotting function
sales_plot = plot(
    "Create a bar chart of sales over time with trend line",
    sample_df
)

# Use with actual data
df = pd.read_csv('sales_data.csv')
fig = sales_plot(df)
fig.savefig('sales.png')
```

### Example 3: NumPy Arrays

```python
import numpy as np
from claudeplotlib import plot

# Sample 2D array
sample = np.random.randn(10, 10)

# Generate heatmap function
heatmap = plot("Create a heatmap with colorbar using viridis colormap", sample)

# Use with actual data
data = np.random.randn(50, 50)
fig = heatmap(data)
fig.savefig('heatmap.png')
```

## API Reference

### `plot(prompt, sample_data, api_key=None, use_cache=True, verbose=False)`

Generate a matplotlib plotting function from a natural language description.

**Parameters:**

- `prompt` (str): Natural language description of the desired plot
- `sample_data` (Any): Sample data matching the structure that will be passed to the generated function
  - Supported types: dict, list, tuple, numpy.ndarray, pandas.DataFrame, pandas.Series, torch.Tensor
- `api_key` (str, optional): Anthropic API key (defaults to `ANTHROPIC_API_KEY` environment variable)
- `use_cache` (bool, optional): Whether to cache generated functions (default: True)
- `verbose` (bool, optional): Print debug information including generated code (default: False)

**Returns:**

A callable function that:
- Accepts data matching the `sample_data` structure
- Returns a matplotlib figure object

**Raises:**

- `ValueError`: If API key is missing or data type is unsupported
- `RuntimeError`: If code generation or execution fails

### Utility Functions

```python
from claudeplotlib import clear_cache, get_cache_size

# Clear the function cache
clear_cache()

# Get number of cached functions
cache_size = get_cache_size()
```

## How It Works

1. **Data Analysis**: The library analyzes your sample data to understand its structure, types, and statistics
2. **Prompt Construction**: Combines your description with data structure information
3. **Code Generation**: Queries Claude API to generate a Python function
4. **Caching**: Hashes the full prompt and caches the generated function
5. **Execution**: Safely executes the generated code and returns the function
6. **Reuse**: On subsequent calls with the same prompt, returns the cached function instantly

## Caching Behavior

Functions are cached based on a hash of:
- Your prompt text
- The data structure description
- The sample data representation

This means:
- ✅ Same prompt + same data structure = cached (instant)
- ❌ Same prompt + different data structure = new function generated
- ❌ Different prompt + same data structure = new function generated

Use `use_cache=False` to disable caching for a specific call.

## Examples

See the `examples/` directory for complete examples:

- `example_dict.py` - Using dict data with numpy arrays
- `example_pandas.py` - Creating dual-axis plots with DataFrames
- `example_numpy.py` - Heatmap visualization with 2D arrays
- `example_caching.py` - Demonstrating caching behavior and performance

Run an example:

```bash
cd examples
python example_dict.py
```

## Tips

1. **Be Specific**: More detailed prompts lead to better plots
   - ✅ "Create a scatter plot with red markers, logarithmic y-axis, and grid lines"
   - ❌ "Make a plot"

2. **Match Data Structure**: The sample data structure must match what you'll pass to the generated function

3. **Use Verbose Mode**: Set `verbose=True` during development to see the generated code

4. **Iterate**: If the plot isn't quite right, refine your prompt and try again

5. **Save API Calls**: The cache saves both time and API costs - reuse prompts when possible

## Requirements

- Python >= 3.8
- matplotlib >= 3.5.0
- anthropic >= 0.18.0

Optional:
- numpy >= 1.20.0
- pandas >= 1.3.0
- torch >= 1.10.0

## License

MIT

## Contributing

Contributions welcome! Please feel free to submit a Pull Request.

## Limitations

- Requires internet connection for API calls (except cached functions)
- Quality depends on Claude's code generation capabilities
- Complex custom visualizations may require manual refinement
- API calls cost money (though caching minimizes this)

## Safety

The library uses Python's `exec()` to run generated code. While the code comes from Claude API (generally trustworthy), you should:

- Review generated code in verbose mode for sensitive applications
- Be cautious with untrusted prompts
- Consider sandboxing if running user-provided prompts

## Support

For issues, questions, or suggestions, please open an issue on GitHub.
