"""
Claude API integration for generating plotting function code.
"""

import os
from typing import Optional
from anthropic import Anthropic


def generate_plot_function_code(
    user_prompt: str,
    data_description: str,
    api_key: Optional[str] = None,
) -> str:
    """
    Use Claude API to generate matplotlib plotting function code.

    Args:
        user_prompt: User's description of the desired plot
        data_description: Text description of the sample data structure
        api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)

    Returns:
        Python code as a string containing the plotting function

    Raises:
        ValueError: If API key is not provided or found in environment
        RuntimeError: If API call fails
    """
    # Get API key
    if api_key is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")

    if not api_key:
        raise ValueError(
            "Anthropic API key not found. Please set ANTHROPIC_API_KEY environment "
            "variable or pass api_key parameter."
        )

    # Initialize client
    client = Anthropic(api_key=api_key)

    # Construct the system and user prompts
    system_prompt = """You are an expert Python programmer specializing in data visualization with matplotlib.
Your task is to generate a complete, working Python function that creates a matplotlib plot based on the user's requirements.

IMPORTANT REQUIREMENTS:
1. The function signature MUST match the data structure provided:
   - For dict data: use the dict keys as keyword arguments
   - For lists/arrays: use appropriate positional arguments
   - For DataFrames: accept a DataFrame parameter
2. The function MUST return a matplotlib figure object (not None)
3. Use matplotlib.pyplot as plt
4. Create clear, well-labeled plots with appropriate titles, axis labels, and legends
5. Handle the data appropriately based on its type and structure
6. Include a docstring explaining what the function does
7. Only output the function code, no explanations or markdown formatting
8. The function should be named 'plot_function'
9. DO NOT include any example usage code or if __name__ == '__main__' blocks
10. DO NOT call plt.show() - just return the figure object"""

    user_message = f"""Generate a matplotlib plotting function based on this request:

USER REQUEST:
{user_prompt}

DATA STRUCTURE:
{data_description}

Remember:
- Match the function signature to the data structure
- For dict data, use keys as keyword arguments
- Return the matplotlib figure object
- Only output the function code itself"""

    try:
        # Call Claude API
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            temperature=0.3,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_message}
            ]
        )

        # Extract the code from the response
        code = response.content[0].text

        # Clean up the code - remove markdown code blocks if present
        code = code.strip()
        if code.startswith("```python"):
            code = code[len("```python"):].strip()
        elif code.startswith("```"):
            code = code[len("```"):].strip()

        if code.endswith("```"):
            code = code[:-len("```")].strip()

        return code

    except Exception as e:
        raise RuntimeError(f"Failed to generate plot function code: {str(e)}") from e


def extract_function_signature(data: any) -> str:
    """
    Determine the function signature based on the data type.

    Args:
        data: The sample data

    Returns:
        A description of the expected function signature
    """
    type_name = type(data).__name__
    module_name = type(data).__module__

    # Handle dict - keys become kwargs
    if isinstance(data, dict):
        keys = list(data.keys())
        return f"Function should accept keyword arguments: {', '.join(keys)}"

    # Handle pandas DataFrame
    if module_name.startswith('pandas') and type_name == 'DataFrame':
        return "Function should accept a DataFrame parameter named 'df'"

    # Handle pandas Series
    if module_name.startswith('pandas') and type_name == 'Series':
        return "Function should accept a Series parameter named 'series'"

    # Handle numpy array
    if module_name == 'numpy' and type_name == 'ndarray':
        return "Function should accept a numpy array parameter named 'data'"

    # Handle torch tensor
    if module_name.startswith('torch') and 'Tensor' in type_name:
        return "Function should accept a torch tensor parameter named 'data'"

    # Handle list/tuple
    if isinstance(data, (list, tuple)):
        return f"Function should accept a {type_name} parameter named 'data'"

    return "Function should accept the data as a parameter named 'data'"
