"""
Utility functions for Video Compression Study Project
"""

import subprocess
import json
import sys
import os


def check_ffmpeg():
    """Check if FFmpeg is installed and accessible."""
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        subprocess.run(["ffprobe", "-version"], capture_output=True, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def run_ffprobe(video_path, *args):
    """Run ffprobe with given arguments and return output."""
    cmd = ["ffprobe", "-v", "error"] + list(args) + [video_path]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"Error running ffprobe: {e.stderr}")
        return None


def get_video_metadata(video_path):
    """Extract video metadata using ffprobe."""
    output = run_ffprobe(
        video_path,
        "-show_streams",
        "-select_streams", "v:0",
        "-of", "json"
    )
    if output:
        return json.loads(output)
    return None


def get_frame_data(video_path):
    """Extract all frame data using ffprobe."""
    output = run_ffprobe(
        video_path,
        "-show_frames",
        "-select_streams", "v:0",
        "-of", "json"
    )
    if output:
        return json.loads(output)
    return None


def format_table(headers, rows):
    """Format data as a text table."""
    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    separator = "-" * (sum(col_widths) + len(headers) * 3 + 1)

    # Header
    table = separator + "\n"
    table += "| " + " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers)) + " |\n"
    table += separator + "\n"

    # Rows
    for row in rows:
        table += "| " + " | ".join(str(cell).ljust(col_widths[i]) for i, cell in enumerate(row)) + " |\n"

    table += separator + "\n"
    return table


def bytes_to_mb(bytes_val):
    """Convert bytes to megabytes."""
    return round(bytes_val / (1024 * 1024), 2)


def bytes_to_kb(bytes_val):
    """Convert bytes to kilobytes."""
    return round(bytes_val / 1024, 2)


def print_progress(current, total, prefix="Progress"):
    """Print progress bar."""
    percent = 100 * (current / float(total))
    bar_length = 50
    filled = int(bar_length * current // total)
    bar = "#" * filled + "-" * (bar_length - filled)
    print(f"\r{prefix}: |{bar}| {percent:.1f}% ({current}/{total})", end="", flush=True)
    if current == total:
        print()


def save_report(filepath, content):
    """Save report to file."""
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"\n[OK] Report saved to: {filepath}")
        return True
    except Exception as e:
        print(f"\n[ERROR] Error saving report: {e}")
        return False


def validate_video_file(video_path):
    """Validate that video file exists."""
    if not os.path.exists(video_path):
        print(f"[ERROR] Video file not found: {video_path}")
        return False
    return True
