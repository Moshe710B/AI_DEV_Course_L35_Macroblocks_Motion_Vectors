"""
Configuration file for Video Compression Study Project
"""

import os

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
VIDEO_FILE = "Mall_Video.mp4"
VIDEO_PATH = os.path.join(BASE_DIR, VIDEO_FILE)

# Output files
REPORT_FILE = os.path.join(OUTPUT_DIR, "video_analysis_report.txt")
OVERLAY_VIDEO = os.path.join(OUTPUT_DIR, "Mall_Video_overlay.mp4")
POSITIONS_LOG = os.path.join(OUTPUT_DIR, "square_positions.json")
COMPARISON_REPORT = os.path.join(OUTPUT_DIR, "comparison_report.txt")

# Module 2: Motion Vector Visualization
NUM_HIGH_MOTION_FRAMES = 5
MIN_FRAME_SPACING = 30  # Minimum frames between selected high-motion frames

# Module 3: Overlay Generation
SQUARE_SIZE = 50  # pixels
SQUARE_COLOR = (0, 0, 255)  # BGR: Red
MIN_SPEED = 2  # pixels per frame
MAX_SPEED = 8  # pixels per frame
DIRECTION_CHANGE_MIN = 10  # frames
DIRECTION_CHANGE_MAX = 30  # frames

# Encoding settings
CODEC = "libx264"
PRESET = "medium"
CRF = 23
PIXEL_FORMAT = "yuv420p"

# Create output directory if it doesn't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)
