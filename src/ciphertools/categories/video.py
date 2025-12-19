"""
Video analysis tools
"""

import argparse
import sys
import os

from ciphertools.lib.video import analyze_video_brightness, normalize_brightness, plot_brightness
from ciphertools.lib.utils import get_output_path


def analyze_brightness(args):
    """Analyze and graph average brightness in video files"""
    parser = argparse.ArgumentParser(
        prog='ciphertools video analyze_brightness',
        description='Analyze average frame brightness in video files and generate graphs',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  ciphertools video analyze_brightness -i "video.mov"
  ciphertools video analyze_brightness -i "video.mp4" --no-display
  ciphertools video analyze_brightness -i "video.mov" -o custom_output

Output:
  - Console: Video statistics (FPS, frame count, average brightness)
  - Files: Raw and normalized brightness graphs saved to output directory
        """
    )
    
    parser.add_argument(
        '-i', '--input',
        required=True,
        dest='video_file',
        help='Video file path to analyze'
    )
    
    parser.add_argument(
        '-o', '--output-dir',
        dest='output_dir',
        help='Custom output directory (default: ciphertools_output)'
    )
    
    parser.add_argument(
        '--no-display',
        action='store_true',
        help="Don't show plot windows, just save files"
    )
    
    parsed_args = parser.parse_args(args)
    
    # Validate input file exists
    if not os.path.exists(parsed_args.video_file):
        print(f"Error: Video file not found: {parsed_args.video_file}", file=sys.stderr)
        sys.exit(1)
    
    # Extract video filename (without path and extension) for disambiguator
    video_basename = os.path.basename(parsed_args.video_file)
    video_name = os.path.splitext(video_basename)[0]
    
    # Analyze video
    print(f"Analyzing video: {parsed_args.video_file}")
    brightness_values, avg_brightness, frame_count, fps = analyze_video_brightness(parsed_args.video_file)
    
    # Display summary statistics
    print(f"Video FPS: {fps}")
    print(f"Total frames: {frame_count}")
    print(f"Overall average brightness: {avg_brightness:.2f}")
    
    # Normalize brightness values
    normalized_values = normalize_brightness(brightness_values, avg_brightness)
    normalized_int = [1 if val else 0 for val in normalized_values]
    
    # Generate and save raw brightness plot
    raw_plot_path = get_output_path(
        name=f"{video_name}_raw", 
        ext="png", 
        custom_dir=parsed_args.output_dir
    )
    plot_brightness(
        brightness_values,
        raw_plot_path,
        title="Average Brightness of Video Over Time",
        ylabel="Average Brightness",
        show=not parsed_args.no_display
    )
    print(f"Saved raw brightness plot to: {raw_plot_path}")
    
    # Generate and save normalized brightness plot
    normalized_plot_path = get_output_path(
        name=f"{video_name}_normalized",
        ext="png",
        custom_dir=parsed_args.output_dir
    )
    plot_brightness(
        normalized_int,
        normalized_plot_path,
        title="Normalized Brightness of Video Over Time",
        ylabel="Normalized Brightness (0=Below Avg, 1=Above Avg)",
        show=not parsed_args.no_display
    )
    print(f"Saved normalized brightness plot to: {normalized_plot_path}")
    
    print("\nAnalysis complete!")
