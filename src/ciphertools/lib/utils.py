"""
Utility functions for ciphertools
"""

import os
import inspect
from datetime import datetime
from typing import Optional


def get_output_path(name: Optional[str] = None, ext: str = "txt", 
                    custom_dir: Optional[str] = None) -> str:
    """
    Generate a consistent output file path with automatic category/tool detection.
    Uses stack inspection to determine the calling function's category and tool name.
    
    Pattern: <output_dir>/<category>_<tool>_<name>_<timestamp>.<ext>
    If name is omitted: <output_dir>/<category>_<tool>_<timestamp>.<ext>
    
    Args:
        name: Optional disambiguator (e.g., 'all', 'ranked', 'raw', 'normalized')
        ext: File extension without dot (default: 'txt')
        custom_dir: Optional custom output directory (default: 'ciphertools_output')
    
    Returns:
        Full path to output file with directory created
    
    Example (called from categories/morse.py::decode_no_spaces):
        >>> get_output_path(name="all", ext="txt")
        'ciphertools_output/morse_decode_no_spaces_all_2025-12-19_12-30-45.txt'
        
        >>> get_output_path(ext="json")
        'ciphertools_output/morse_decode_no_spaces_2025-12-19_12-30-45.json'
    """
    # Inspect call stack to find caller's module and function
    frame = inspect.currentframe()
    caller_frame = frame.f_back
    
    # Get function name from caller
    tool = caller_frame.f_code.co_name
    
    # Get module name from caller and extract category
    caller_module = inspect.getmodule(caller_frame)
    module_parts = caller_module.__name__.split('.')
    
    # Extract category (e.g., 'categories.morse' -> 'morse')
    if 'categories' in module_parts:
        category_idx = module_parts.index('categories') + 1
        category = module_parts[category_idx] if category_idx < len(module_parts) else 'unknown'
    else:
        category = 'unknown'
    
    # Build filename parts
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    
    if name:
        filename = f"{category}_{tool}_{name}_{timestamp}.{ext}"
    else:
        filename = f"{category}_{tool}_{timestamp}.{ext}"
    
    # Determine output directory
    output_dir = custom_dir if custom_dir else "ciphertools_output"
    os.makedirs(output_dir, exist_ok=True)
    
    return os.path.join(output_dir, filename)
