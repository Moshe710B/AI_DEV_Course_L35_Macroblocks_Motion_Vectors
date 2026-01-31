"""
Module 4: Comparative Analysis
Compares compression metrics between original and overlay videos.
"""

import os
from collections import Counter
import config
import utils


def extract_comparison_data(video_path):
    """Extract key metrics for comparison."""
    print(f"  → Analyzing {os.path.basename(video_path)}...")
    metadata = utils.get_video_metadata(video_path)
    if not metadata:
        return None
    stream, frame_data = metadata.get("streams", [{}])[0], utils.get_frame_data(video_path)
    if not frame_data:
        return None

    frames, frame_types, frame_sizes, total_size = frame_data.get("frames", []), [], {"I": [], "P": [], "B": []}, 0
    for frame in frames:
        pict_type, size = frame.get("pict_type", "?"), int(frame.get("pkt_size", 0))
        frame_types.append(pict_type)
        if pict_type in frame_sizes:
            frame_sizes[pict_type].append(size)
        total_size += size

    type_counts, total_frames = Counter(frame_types), len(frame_types)
    return {
        "file_size": os.path.getsize(video_path), "total_frames": total_frames,
        "duration": float(stream.get("duration", 0)),
        "bit_rate": int(stream.get("bit_rate", 0)) if stream.get("bit_rate") else None,
        "frame_counts": {k: type_counts.get(k, 0) for k in ["I", "P", "B"]},
        "frame_sizes": {k: {"avg": round(sum(frame_sizes[k]) / len(frame_sizes[k])) if frame_sizes[k] else 0,
                            "total": sum(frame_sizes[k])} for k in ["I", "P", "B"]},
        "compression_ratio": round(os.path.getsize(video_path) / total_size if total_size > 0 else 0, 3)
    }


def calculate_differences(original, overlay):
    """Calculate differences between original and overlay."""
    diffs = {
        "file_size_diff": overlay["file_size"] - original["file_size"],
        "file_size_percent": round(100 * (overlay["file_size"] - original["file_size"]) / original["file_size"], 2),
        "frame_counts": {f: overlay["frame_counts"][f] - original["frame_counts"][f] for f in ["I", "P", "B"]},
        "frame_sizes": {}
    }

    if original["bit_rate"] and overlay["bit_rate"]:
        diff = overlay["bit_rate"] - original["bit_rate"]
        diffs.update({"bitrate_diff": diff, "bitrate_percent": round(100 * diff / original["bit_rate"], 2)})
    else:
        diffs.update({"bitrate_diff": None, "bitrate_percent": None})

    for f in ["I", "P", "B"]:
        diff = overlay["frame_sizes"][f]["avg"] - original["frame_sizes"][f]["avg"]
        diffs["frame_sizes"][f] = {"diff": diff, "percent": round(100 * diff / original["frame_sizes"][f]["avg"], 2) if original["frame_sizes"][f]["avg"] > 0 else 0}
    return diffs


def generate_comparison_report(original, overlay, diffs):
    """Generate formatted comparison report."""
    sep, div = "=" * 65, "-" * 65
    report = f"{sep}\nCOMPRESSION COMPARISON REPORT\n{sep}\n"
    report += f"Original: {os.path.basename(config.VIDEO_PATH)}\nOverlay:  {os.path.basename(config.OVERLAY_VIDEO)}\n{sep}\n\n"

    rows = [["Original", f"{utils.bytes_to_mb(original['file_size'])} MB"],
            ["Overlay", f"{utils.bytes_to_mb(overlay['file_size'])} MB"],
            ["Difference", f"{utils.bytes_to_mb(diffs['file_size_diff'])} MB ({diffs['file_size_percent']:+.2f}%)"]]
    report += f"1. FILE SIZE COMPARISON\n{div}\n{utils.format_table(['Metric', 'Value'], rows)}"

    if diffs["bitrate_diff"]:
        rows = [["Original", f"{round(original['bit_rate'] / 1_000_000, 2)} Mbps"],
                ["Overlay", f"{round(overlay['bit_rate'] / 1_000_000, 2)} Mbps"],
                ["Difference", f"{round(diffs['bitrate_diff'] / 1_000_000, 2)} Mbps ({diffs['bitrate_percent']:+.2f}%)"]]
        report += f"\n2. BITRATE COMPARISON\n{div}\n{utils.format_table(['Metric', 'Value'], rows)}"

    rows = [[f"{f}-Frame", original["frame_counts"][f], overlay["frame_counts"][f], f"{diffs['frame_counts'][f]:+d}"] for f in ["I", "P", "B"]]
    report += f"\n3. FRAME TYPE DISTRIBUTION COMPARISON\n{div}\n{utils.format_table(['Frame Type', 'Original', 'Overlay', 'Difference'], rows)}"

    rows = [[f"{f}-Frame", utils.bytes_to_kb(original["frame_sizes"][f]["avg"]), utils.bytes_to_kb(overlay["frame_sizes"][f]["avg"]),
             f"{utils.bytes_to_kb(diffs['frame_sizes'][f]['diff']):+.2f} KB ({diffs['frame_sizes'][f]['percent']:+.2f}%)"] for f in ["I", "P", "B"]]
    report += f"\n4. AVERAGE FRAME SIZE COMPARISON\n{div}\n{utils.format_table(['Frame Type', 'Original (KB)', 'Overlay (KB)', 'Difference'], rows)}"

    rows = []
    for f in ["I", "P", "B"]:
        orig, over = original["frame_sizes"][f]["total"], overlay["frame_sizes"][f]["total"]
        diff, pct = over - orig, round(100 * (over - orig) / orig, 2) if orig > 0 else 0
        rows.append([f"{f}-Frame", utils.bytes_to_mb(orig), utils.bytes_to_mb(over), f"{utils.bytes_to_mb(diff):+.2f} MB ({pct:+.2f}%)"])
    report += f"\n5. TOTAL SIZE BY FRAME TYPE\n{div}\n{utils.format_table(['Frame Type', 'Original (MB)', 'Overlay (MB)', 'Difference'], rows)}"

    report += f"\n6. ANALYSIS SUMMARY\n{div}\n"
    report += f"The overlay video is {diffs['file_size_percent']:+.2f}% {'larger' if diffs['file_size_percent'] > 0 else 'smaller'} than the original.\n\n"
    report += "Key Observations:\n"
    for f in ["I", "P", "B"]:
        if abs(diffs["frame_sizes"][f]["percent"]) > 1:
            report += f"  - {f}-frames are {diffs['frame_sizes'][f]['percent']:+.2f}% {'larger' if diffs['frame_sizes'][f]['percent'] > 0 else 'smaller'} on average\n"
    report += "\nThis demonstrates how overlaid objects affect motion compensation\nand compression efficiency, particularly in P and B frames.\n"
    return report + f"\n{sep}\n"


def main():
    """Main execution function."""
    sep = "=" * 65
    print(f"\n{sep}\nMODULE 4: COMPARATIVE ANALYSIS\n{sep}\n")

    if not utils.check_ffmpeg() or not utils.validate_video_file(config.VIDEO_PATH):
        return

    if not os.path.exists(config.OVERLAY_VIDEO):
        print(f"✗ Error: Overlay video not found\n  Please run Module 3 first.")
        return

    print("Comparing videos...\n")
    original_stats, overlay_stats = extract_comparison_data(config.VIDEO_PATH), extract_comparison_data(config.OVERLAY_VIDEO)
    if not original_stats or not overlay_stats:
        return print("✗ Failed to extract comparison data")

    print("\n→ Calculating differences...\n→ Generating report...\n")
    report = generate_comparison_report(original_stats, overlay_stats, calculate_differences(original_stats, overlay_stats))
    print(report)
    utils.save_report(config.COMPARISON_REPORT, report)


if __name__ == "__main__":
    main()
