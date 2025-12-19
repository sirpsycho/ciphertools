"""
Morse code decoding tools
"""

import argparse
import sys
import json

from ciphertools.lib.morse import find_all_decodings, rank_translations
from ciphertools.lib.utils import get_output_path


def decode_no_spaces(args):
    """Decode morse code without spaces between letters"""
    parser = argparse.ArgumentParser(
        prog='ciphertools morse decode_no_spaces',
        description='Decode morse code without spaces between letters by finding all possible splits',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  ciphertools morse decode_no_spaces -i "...---..."
  ciphertools morse decode_no_spaces -i "...---..." --no-rank
  ciphertools morse decode_no_spaces -i "...---..." -r -s

Morse Code Reference:
  A: .-    B: -...  C: -.-.  D: -..   E: .     F: ..-.
  G: --.   H: ....  I: ..    J: .---  K: -.-   L: .-..
  M: --    N: -.    O: ---   P: .--.  Q: --.-  R: .-.
  S: ...   T: -     U: ..-   V: ...-  W: .--   X: -..-
  Y: -.--  Z: --..  0-9: Various patterns
        """
    )
    
    parser.add_argument(
        '-i', '--input',
        required=True,
        dest='morse_input',
        help='Morse code input as dots (.) and dashes (-)'
    )
    
    parser.add_argument(
        '-o', '--output-dir',
        dest='output_dir',
        help='Custom output directory (default: ciphertools_output)'
    )
    
    parser.add_argument(
        '-r', '--reverse',
        action='store_true',
        help='Also try decoding the input string in reverse'
    )

    parser.add_argument(
        '-s', '--swap',
        action='store_true',
        help='Also try decoding with "." and "-" swapped'
    )

    parser.add_argument(
        '--num-results',
        type=int,
        default=25,
        dest='num_results',
        help='Number of top translations to display (default: 25)'
    )
    
    parser.add_argument(
        '--no-rank',
        action='store_true',
        help='Skip ranking (only generate translations_all.txt)'
    )
    
    parsed_args = parser.parse_args(args)
    
    # Validate input
    morse_input = parsed_args.morse_input.strip()
    if not all(c in '.-' for c in morse_input):
        print("Error: Input must contain only dots (.) and dashes (-)", file=sys.stderr)
        sys.exit(1)
    
    if not morse_input:
        print("Error: Input cannot be empty", file=sys.stderr)
        sys.exit(1)
    
    # Find all decodings
    print(f"Decoding morse input: {morse_input}")
    all_results = find_all_decodings(morse_input)
    
    if parsed_args.reverse:
        reversed_input = morse_input[::-1]
        print(f"Also decoding reversed: {reversed_input}")
        all_results.extend(find_all_decodings(reversed_input))

    if parsed_args.swap:
        swapped_input = morse_input.replace(".", "x").replace("-", ".").replace("x", "-")
        print(f"Also decoding swapped: {swapped_input}")
        all_results.extend(find_all_decodings(swapped_input))
        if parsed_args.reverse:
            all_results.extend(find_all_decodings(swapped_input[::-1]))
    
    print(f"Found {len(all_results)} total translation(s)")
    
    # Write all translations
    all_file = get_output_path(name="all", ext="txt", custom_dir=parsed_args.output_dir)
    with open(all_file, 'w') as f:
        for translation in all_results:
            f.write(translation + '\n')
    print(f"Saved all translations to: {all_file}")
    
    # Skip ranking if requested
    if parsed_args.no_rank:
        print("Skipping ranking (--no-rank flag set)")
        return
    
    # Rank translations
    print("=" * 50)
    all_ranked = rank_translations(all_results)
    
    if all_ranked:
        display_count = min(parsed_args.num_results, len(all_ranked))
        print(f"\nTop {display_count} most likely translation(s) (of {len(all_ranked)} total):")
        for i, (translation, words, score) in enumerate(all_ranked[:display_count], 1):
            word_phrase = ' '.join(words)
            print(f"{i}. {word_phrase} (Score: {score:.2f})")
        
        # Save all ranked translations
        ranked_file = get_output_path(name="ranked", ext="json", custom_dir=parsed_args.output_dir)
        ranked_data = [
            {
                "rank": i,
                "translation": ' '.join(words),
                "raw": translation,
                "score": round(score, 2)
            }
            for i, (translation, words, score) in enumerate(all_ranked, 1)
        ]
        with open(ranked_file, 'w') as f:
            json.dump(ranked_data, f, indent=2)
        print(f"\nSaved all {len(all_ranked)} ranked translations to: {ranked_file}")
    else:
        print("\nNo translations could be segmented into valid English words.")
