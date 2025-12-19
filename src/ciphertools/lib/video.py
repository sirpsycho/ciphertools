"""
Core video analysis logic
"""

import cv2
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from typing import List, Tuple


def analyze_video_brightness(video_path: str) -> Tuple[List[float], float, int, float]:
    """
    Analyze brightness for each frame in a video.
    
    Args:
        video_path: Path to video file
    
    Returns:
        Tuple of (brightness_values, average_brightness, frame_count, fps)
    
    Raises:
        ValueError: If video cannot be opened
    """
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        raise ValueError(f'Could not open video file "{video_path}"')
    
    brightness_values = []
    fps = cap.get(cv2.CAP_PROP_FPS)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Convert to HSV and get average V (brightness) channel
        hsv_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        avg_brightness = hsv_frame[:, :, 2].mean()
        brightness_values.append(avg_brightness)
    
    cap.release()
    
    frame_count = len(brightness_values)
    overall_avg = sum(brightness_values) / frame_count if frame_count > 0 else 0
    
    return brightness_values, overall_avg, frame_count, fps


def normalize_brightness(values: List[float], threshold: float) -> List[bool]:
    """
    Normalize brightness values to boolean (above/below threshold).
    
    Args:
        values: Raw brightness values
        threshold: Threshold value (typically overall average)
    
    Returns:
        List of booleans indicating if each value is above threshold
    """
    return [val > threshold for val in values]


def plot_brightness(values: List[float], output_path: str, 
                   title: str = "Average Brightness Over Time",
                   ylabel: str = "Average Brightness",
                   show: bool = False):
    """
    Plot brightness values and save to file.
    
    Args:
        values: Brightness values to plot
        output_path: Where to save the plot
        title: Plot title
        ylabel: Y-axis label
        show: Whether to display plot window (default: False)
    """
    frame_numbers = list(range(len(values)))
    
    plt.figure()
    plt.plot(frame_numbers, values)
    plt.xlabel("Frame Number")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.savefig(output_path)
    
    if show:
        plt.show()
    
    plt.close()
