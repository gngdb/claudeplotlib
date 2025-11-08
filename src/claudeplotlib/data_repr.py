"""
Data representation utilities for converting various data types to text descriptions.
"""

import json
from typing import Any, Dict, List, Tuple


def describe_data(data: Any) -> str:
    """
    Convert various data types to a text description suitable for LLM prompts.

    Args:
        data: The data to describe (dict, list, numpy array, pandas DataFrame, etc.)

    Returns:
        A string description of the data structure and contents
    """
    # Try to detect the type and use appropriate handler
    type_name = type(data).__name__
    module_name = type(data).__module__

    # Handle pandas DataFrame
    if module_name.startswith('pandas') and type_name == 'DataFrame':
        return _describe_pandas_dataframe(data)

    # Handle pandas Series
    if module_name.startswith('pandas') and type_name == 'Series':
        return _describe_pandas_series(data)

    # Handle numpy array
    if module_name == 'numpy' and type_name == 'ndarray':
        return _describe_numpy_array(data)

    # Handle torch tensor
    if module_name.startswith('torch') and 'Tensor' in type_name:
        return _describe_torch_tensor(data)

    # Handle dict
    if isinstance(data, dict):
        return _describe_dict(data)

    # Handle list/tuple
    if isinstance(data, (list, tuple)):
        return _describe_list(data)

    # Fallback to basic representation
    return f"Data type: {type_name}\nValue: {str(data)[:500]}"


def _describe_dict(data: Dict) -> str:
    """Describe a dictionary's structure and sample values."""
    lines = ["Data type: dict"]
    lines.append(f"Keys: {list(data.keys())}")

    # Show structure and sample values
    for key, value in data.items():
        value_type = type(value).__name__
        value_module = type(value).__module__

        if value_module == 'numpy' and value_type == 'ndarray':
            lines.append(f"  {key}: numpy array, shape={value.shape}, dtype={value.dtype}")
        elif value_module.startswith('pandas') and value_type == 'DataFrame':
            lines.append(f"  {key}: pandas DataFrame, shape={value.shape}, columns={list(value.columns)}")
        elif value_module.startswith('pandas') and value_type == 'Series':
            lines.append(f"  {key}: pandas Series, length={len(value)}, dtype={value.dtype}")
        elif isinstance(value, (list, tuple)):
            lines.append(f"  {key}: {value_type}, length={len(value)}, sample={value[:3]}")
        else:
            value_str = str(value)[:100]
            lines.append(f"  {key}: {value_type}, value={value_str}")

    return "\n".join(lines)


def _describe_list(data: List) -> str:
    """Describe a list or tuple's contents."""
    type_name = "list" if isinstance(data, list) else "tuple"
    lines = [f"Data type: {type_name}"]
    lines.append(f"Length: {len(data)}")

    if len(data) > 0:
        first_elem_type = type(data[0]).__name__
        lines.append(f"Element type (first): {first_elem_type}")
        lines.append(f"Sample (first 5): {data[:5]}")

    return "\n".join(lines)


def _describe_numpy_array(data) -> str:
    """Describe a numpy array's shape, dtype, and statistics."""
    lines = ["Data type: numpy.ndarray"]
    lines.append(f"Shape: {data.shape}")
    lines.append(f"Dtype: {data.dtype}")

    # Only compute stats for numeric dtypes
    if data.dtype.kind in 'biufc':  # bool, int, uint, float, complex
        try:
            import numpy as np
            lines.append(f"Min: {np.min(data)}")
            lines.append(f"Max: {np.max(data)}")
            lines.append(f"Mean: {np.mean(data)}")
            lines.append(f"Std: {np.std(data)}")
        except Exception:
            pass

    # Show sample if 1D
    if len(data.shape) == 1 and len(data) > 0:
        lines.append(f"Sample (first 5): {data[:5]}")

    return "\n".join(lines)


def _describe_pandas_dataframe(data) -> str:
    """Describe a pandas DataFrame's structure and contents."""
    lines = ["Data type: pandas.DataFrame"]
    lines.append(f"Shape: {data.shape} (rows, columns)")
    lines.append(f"Columns: {list(data.columns)}")

    # Show dtypes
    lines.append("\nColumn dtypes:")
    for col, dtype in data.dtypes.items():
        lines.append(f"  {col}: {dtype}")

    # Show head
    lines.append("\nFirst few rows:")
    lines.append(data.head(3).to_string())

    # Show basic statistics for numeric columns
    numeric_cols = data.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        lines.append("\nNumeric column statistics:")
        lines.append(data[numeric_cols].describe().to_string())

    return "\n".join(lines)


def _describe_pandas_series(data) -> str:
    """Describe a pandas Series."""
    lines = ["Data type: pandas.Series"]
    lines.append(f"Length: {len(data)}")
    lines.append(f"Dtype: {data.dtype}")

    if data.name:
        lines.append(f"Name: {data.name}")

    # Show sample
    lines.append(f"\nFirst few values:")
    lines.append(data.head(5).to_string())

    # Show statistics for numeric series
    if data.dtype.kind in 'biufc':
        lines.append("\nStatistics:")
        lines.append(data.describe().to_string())

    return "\n".join(lines)


def _describe_torch_tensor(data) -> str:
    """Describe a PyTorch tensor's properties."""
    lines = ["Data type: torch.Tensor"]
    lines.append(f"Shape: {tuple(data.shape)}")
    lines.append(f"Dtype: {data.dtype}")
    lines.append(f"Device: {data.device}")

    # Compute stats if on CPU or move to CPU
    try:
        cpu_data = data.cpu() if data.device.type != 'cpu' else data
        if cpu_data.dtype in [eval(f"__import__('torch').{t}") for t in ['float32', 'float64', 'int32', 'int64']]:
            lines.append(f"Min: {cpu_data.min().item()}")
            lines.append(f"Max: {cpu_data.max().item()}")
            lines.append(f"Mean: {cpu_data.float().mean().item()}")
            lines.append(f"Std: {cpu_data.float().std().item()}")
    except Exception:
        pass

    # Show sample if 1D
    if len(data.shape) == 1 and data.shape[0] > 0:
        try:
            sample = data[:5].cpu().tolist()
            lines.append(f"Sample (first 5): {sample}")
        except Exception:
            pass

    return "\n".join(lines)


def to_json_serializable(data: Any) -> Any:
    """
    Convert data to a JSON-serializable format, handling numpy arrays,
    torch tensors, and pandas DataFrames.

    Args:
        data: The data to convert

    Returns:
        JSON-serializable version of the data
    """
    type_name = type(data).__name__
    module_name = type(data).__module__

    # Handle pandas DataFrame
    if module_name.startswith('pandas') and type_name == 'DataFrame':
        return data.to_dict('list')

    # Handle pandas Series
    if module_name.startswith('pandas') and type_name == 'Series':
        return data.tolist()

    # Handle numpy array
    if module_name == 'numpy' and type_name == 'ndarray':
        return data.tolist()

    # Handle torch tensor
    if module_name.startswith('torch') and 'Tensor' in type_name:
        return data.cpu().tolist()

    # Handle dict recursively
    if isinstance(data, dict):
        return {k: to_json_serializable(v) for k, v in data.items()}

    # Handle list/tuple recursively
    if isinstance(data, (list, tuple)):
        return [to_json_serializable(item) for item in data]

    # Return as-is if already serializable
    return data
