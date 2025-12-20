#!/usr/bin/env python3
"""
Ciphertools - A unified CLI for cryptanalysis and decoding tools
"""

import sys
import argparse
from ciphertools.categories import morse, video

# Define available categories and their tools
CATEGORIES = {
    'morse': {
        'description': 'Morse code decoding tools',
        'tools': {
            'encode': {
                'function': morse.encode,
                'description': 'Encode text to morse code'
            },
            'decode': {
                'function': morse.decode,
                'description': 'Decode morse code to text'
            },
            'decode_no_spaces': {
                'function': morse.decode_no_spaces,
                'description': 'Decode morse code without spaces between letters'
            }
        }
    },
    'video': {
        'description': 'Video analysis tools',
        'tools': {
            'analyze_brightness': {
                'function': video.analyze_brightness,
                'description': 'Analyze and graph average brightness in video files'
            }
        }
    }
}


def main():
    """Main entry point for ciphertools CLI"""
    
    # Create root parser
    parser = argparse.ArgumentParser(
        prog='ciphertools',
        description='A unified CLI for cryptanalysis and decoding tools',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=_get_categories_help()
    )
    
    # Add category as positional argument
    parser.add_argument(
        'category',
        nargs='?',
        choices=CATEGORIES.keys(),
        help='Tool category to use'
    )
    
    # Parse only the category (first argument)
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)
    
    # Special case: if first arg is -h or --help, show root help
    if sys.argv[1] in ['-h', '--help']:
        parser.print_help()
        sys.exit(0)
    
    category = sys.argv[1]
    
    # Validate category
    if category not in CATEGORIES:
        print(f"Error: Unknown category '{category}'")
        print(f"\nAvailable categories: {', '.join(CATEGORIES.keys())}")
        print(f"Use 'ciphertools -h' for help")
        sys.exit(1)
    
    # Check if user wants category help
    if len(sys.argv) == 2 or (len(sys.argv) == 3 and sys.argv[2] in ['-h', '--help']):
        _print_category_help(category)
        sys.exit(0)
    
    # Get tool name
    if len(sys.argv) < 3:
        _print_category_help(category)
        sys.exit(1)
    
    tool = sys.argv[2]
    
    # Validate tool
    if tool not in CATEGORIES[category]['tools']:
        print(f"Error: Unknown tool '{tool}' in category '{category}'")
        print(f"\nAvailable tools in '{category}':")
        for tool_name, tool_info in CATEGORIES[category]['tools'].items():
            print(f"  {tool_name}: {tool_info['description']}")
        sys.exit(1)
    
    # Call the tool function with remaining arguments
    tool_function = CATEGORIES[category]['tools'][tool]['function']
    tool_args = sys.argv[3:]  # Pass remaining args to the tool
    tool_function(tool_args)


def _get_categories_help():
    """Generate help text showing available categories"""
    lines = ["\nAvailable categories:"]
    for cat_name, cat_info in CATEGORIES.items():
        lines.append(f"  {cat_name:15} {cat_info['description']}")
    lines.append("\nUse 'ciphertools <category> -h' to see tools in a category")
    return '\n'.join(lines)


def _print_category_help(category):
    """Print help for a specific category"""
    cat_info = CATEGORIES[category]
    print(f"ciphertools {category} - {cat_info['description']}")
    print(f"\nUsage: ciphertools {category} <tool> [options]")
    print(f"\nAvailable tools:")
    for tool_name, tool_info in cat_info['tools'].items():
        print(f"  {tool_name:20} {tool_info['description']}")
    print(f"\nUse 'ciphertools {category} <tool> -h' for tool-specific help")


if __name__ == '__main__':
    main()
