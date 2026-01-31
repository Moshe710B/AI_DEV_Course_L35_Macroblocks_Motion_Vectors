"""
Module 1: Video Information Extraction
Extracts comprehensive video metadata, GOP structure, and bitrate distribution.
"""

import json
import os
from collections import Counter
import config
import utils


def extract_basic_info(metadata):
    """Extract basic video information from metadata."""
    stream = metadata.get("streams", [{}])[0]

    width = stream.get("width", "N/A")
    height = stream.get("height", "N/A")
    codec = stream.get("codec_name", "N/A")
    pix_fmt = stream.get("pix_fmt", "N/A")
    duration = float(stream.get("duration", 0))
    bit_rate = int(stream.get("bit_rate", 0)) if stream.get("bit_rate") else None

    # Parse frame rate
    fps_str = stream.get("r_frame_rate", "0/1")
    fps_parts = fps_str.split("/")
    fps = int(fps_parts[0]) / int(fps_parts[1]) if len(fps_parts) == 2 else 0

    return {
        "resolution": f"{width}x{height}",
        "duration": round(duration, 2),
        "fps": round(fps, 2),
        "codec": codec.upper(),
        "pix_fmt": pix_fmt,
        "bit_rate": bit_rate,
    }


def analyze_frames(frame_data):
    """Analyze frame types and calculate statistics."""
    frames = frame_data.get("frames", [])

    frame_types = []
    frame_sizes = {"I": [], "P": [], "B": []}

    for frame in frames:
        pict_type = frame.get("pict_type", "?")
        frame_types.append(pict_type)

        size = int(frame.get("pkt_size", 0))
        if pict_type in frame_sizes:
            frame_sizes[pict_type].append(size)

    # Count frame types
    type_counts = Counter(frame_types)
    total_frames = len(frame_types)

    stats = {}
    for ftype in ["I", "P", "B"]:
        count = type_counts.get(ftype, 0)
        sizes = frame_sizes[ftype]

        stats[ftype] = {
            "count": count,
            "percentage": round(100 * count / total_frames, 1) if total_frames > 0 else 0,
            "avg_size": round(sum(sizes) / len(sizes)) if sizes else 0,
            "total_size": sum(sizes),
            "min_size": min(sizes) if sizes else 0,
            "max_size": max(sizes) if sizes else 0,
        }

    return stats, frame_types, total_frames


def calculate_gop_structure(frame_types):
    """Determine GOP size and pattern."""
    gop_size = 0
    gop_pattern = ""

    # Find first I-frame and measure to next I-frame
    try:
        first_i = frame_types.index("I")
        remaining = frame_types[first_i + 1:]

        if "I" in remaining:
            next_i = remaining.index("I")
            gop_size = next_i + 1
            gop_pattern = "".join(frame_types[first_i:first_i + gop_size])
        else:
            gop_size = len(frame_types) - first_i
            gop_pattern = "".join(frame_types[first_i:])
    except ValueError:
        gop_pattern = "No I-frames found"
        gop_size = 0

    return gop_size, gop_pattern


def generate_report(video_path, basic_info, frame_stats, gop_size, gop_pattern, total_frames):
    """Generate formatted text report."""
    file_size = os.path.getsize(video_path)
    sep = "=" * 65
    div = "-" * 65

    # Build report sections
    report = f"{sep}\nVIDEO COMPRESSION ANALYSIS REPORT\n{sep}\n"
    report += f"File: {os.path.basename(video_path)}\n{sep}\n\n"

    # Basic info
    rows = [["Resolution", basic_info["resolution"]], ["Duration", f"{basic_info['duration']} seconds"],
            ["Frame Rate", f"{basic_info['fps']} fps"], ["Total Frames", total_frames],
            ["Codec", basic_info["codec"]], ["Pixel Format", basic_info["pix_fmt"]],
            ["File Size", f"{utils.bytes_to_mb(file_size)} MB"]]
    if basic_info["bit_rate"]:
        rows.append(["Average Bitrate", f"{round(basic_info['bit_rate'] / 1_000_000, 2)} Mbps"])
    report += f"1. BASIC VIDEO INFORMATION\n{div}\n{utils.format_table(['Parameter', 'Value'], rows)}"

    # GOP structure
    gop_pat = gop_pattern[:50] + "..." if len(gop_pattern) > 50 else gop_pattern
    rows = [["GOP Size", f"{gop_size} frames"], ["GOP Pattern", gop_pat],
            ["I-Frame Interval", f"Every {gop_size} frames" if gop_size > 0 else "N/A"]]
    report += f"\n2. GOP STRUCTURE\n{div}\n{utils.format_table(['Parameter', 'Value'], rows)}"

    # Frame distribution
    rows = [[f"{f}-Frame", frame_stats[f]["count"], f"{frame_stats[f]['percentage']}%",
             utils.bytes_to_kb(frame_stats[f]["avg_size"]),
             utils.bytes_to_mb(frame_stats[f]["total_size"])] for f in ["I", "P", "B"]]
    report += f"\n3. FRAME TYPE DISTRIBUTION\n{div}\n"
    report += utils.format_table(["Frame Type", "Count", "Percentage", "Avg Size (KB)", "Total Size (MB)"], rows)

    # Bitrate distribution
    rows = [[f"{f}-Frame", utils.bytes_to_kb(frame_stats[f]["min_size"]),
             utils.bytes_to_kb(frame_stats[f]["max_size"]),
             utils.bytes_to_kb(frame_stats[f]["avg_size"])] for f in ["I", "P", "B"]]
    report += f"\n4. BITRATE DISTRIBUTION\n{div}\n"
    report += utils.format_table(["Frame Type", "Min (KB)", "Max (KB)", "Mean (KB)"], rows)

    return report + f"\n{sep}\n"


def main():
    """Main execution function."""
    sep = "=" * 65
    print(f"\n{sep}\nMODULE 1: VIDEO INFORMATION EXTRACTION\n{sep}\n")

    if not utils.check_ffmpeg() or not utils.validate_video_file(config.VIDEO_PATH):
        return

    print(f"Analyzing: {config.VIDEO_FILE}\n")

    # Extract and process data
    print("→ Extracting video metadata...")
    metadata = utils.get_video_metadata(config.VIDEO_PATH)
    if not metadata:
        return print("✗ Failed to extract metadata")
    basic_info = extract_basic_info(metadata)
    print("✓ Metadata extracted\n→ Analyzing frames (this may take a moment)...")

    frame_data = utils.get_frame_data(config.VIDEO_PATH)
    if not frame_data:
        return print("✗ Failed to extract frame data")
    frame_stats, frame_types, total_frames = analyze_frames(frame_data)
    print("✓ Frame analysis complete\n→ Calculating GOP structure...")

    gop_size, gop_pattern = calculate_gop_structure(frame_types)
    print("✓ GOP structure determined\n→ Generating report...")

    report = generate_report(config.VIDEO_PATH, basic_info, frame_stats, gop_size, gop_pattern, total_frames)
    print("\n" + report)
    utils.save_report(config.REPORT_FILE, report)


if __name__ == "__main__":
    main()
