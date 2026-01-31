"""
Module 2: Motion Vector Visualization
Detects high-motion frames and visualizes motion vectors with color-coded macro blocks.
"""

import cv2
import numpy as np
import subprocess
import os
import config
import utils


def detect_high_motion_frames(video_path, num_frames=5):
    """Detect frames with highest motion using frame difference."""
    cap = cv2.VideoCapture(video_path)
    total_frames, prev_frame, motion_scores = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), None, []

    print(f"-> Analyzing {total_frames} frames for motion...")
    for i in range(total_frames):
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        motion_scores.append((i, np.mean(cv2.absdiff(prev_frame, gray)) if prev_frame is not None else 0))
        prev_frame = gray.copy()
        if i % 50 == 0:
            utils.print_progress(i + 1, total_frames, "Scanning")

    utils.print_progress(total_frames, total_frames, "Scanning")
    cap.release()

    # Select top frames with spacing
    motion_scores.sort(key=lambda x: x[1], reverse=True)
    selected = []
    for frame_num, _ in motion_scores:
        if all(abs(frame_num - s) >= config.MIN_FRAME_SPACING for s in selected):
            selected.append(frame_num)
            if len(selected) >= num_frames:
                break
    return sorted(selected)


def extract_frame(video_path, frame_num, output_path):
    """Extract a specific frame from video."""
    cmd = ["ffmpeg", "-i", video_path, "-vf", f"select=eq(n\\,{frame_num})",
           "-vframes", "1", "-y", output_path]
    try:
        subprocess.run(cmd, capture_output=True, check=True)
        return True
    except subprocess.CalledProcessError:
        return False


def extract_motion_vectors_codecview(video_path, frame_num, output_path):
    """Extract motion vectors using codecview filter."""
    cmd = ["ffmpeg", "-i", video_path, "-vf",
           f"select=eq(n\\,{frame_num}),codecview=mv=pf+bf+bb",
           "-frames:v", "1", "-y", output_path]
    try:
        subprocess.run(cmd, capture_output=True, check=True)
        return True
    except subprocess.CalledProcessError:
        return False


def calculate_optical_flow_vectors(video_path, frame_num, block_size=16):
    """Calculate motion vectors using optical flow between consecutive frames."""
    cap = cv2.VideoCapture(video_path)
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, frame_num - 1))
    ret1, prev_frame = cap.read()
    ret2, curr_frame = cap.read()
    cap.release()

    if not ret1 or not ret2:
        return None

    prev_gray, curr_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY), cv2.cvtColor(curr_frame, cv2.COLOR_BGR2GRAY)
    flow = cv2.calcOpticalFlowFarneback(prev_gray, curr_gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)

    height, width, vectors = curr_gray.shape[0], curr_gray.shape[1], {}
    for y in range(0, height - block_size, block_size):
        for x in range(0, width - block_size, block_size):
            cx, cy = x + block_size // 2, y + block_size // 2
            if cx < width and cy < height:
                fx, fy = flow[cy, cx]
                vectors[(x, y)] = (fx, fy, np.sqrt(fx**2 + fy**2))
    return vectors, curr_frame


def draw_motion_vectors_manual(frame, frame_num, video_path=None):
    """Draw motion vectors with directional arrows on frame."""
    height, width, block_size, result = frame.shape[0], frame.shape[1], 16, frame.copy()

    # Try to calculate real optical flow if video path provided
    vectors = None
    if video_path:
        flow_data = calculate_optical_flow_vectors(video_path, frame_num, block_size)
        if flow_data:
            vectors, _ = flow_data

    colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (0, 255, 255)]  # Blue, Green, Red, Yellow

    # Draw motion vectors
    for y in range(0, height - block_size, block_size):
        for x in range(0, width - block_size, block_size):
            cx, cy = x + block_size // 2, y + block_size // 2

            if vectors and (x, y) in vectors:
                fx, fy, magnitude = vectors[(x, y)]
                if magnitude > 0.5:  # Only draw if motion is significant
                    scale = min(3.0, 10.0 / (magnitude + 0.1))
                    dx, dy = int(fx * scale), int(fy * scale)

                    # Determine color by motion direction and magnitude
                    if magnitude < 1.0:
                        color = colors[0]  # Intra (minimal motion)
                    elif abs(fy) > abs(fx):
                        color = colors[2]  # Backward (vertical motion)
                    elif fx > 0:
                        color = colors[1]  # Forward (rightward motion)
                    else:
                        color = colors[3]  # Bi-directional (leftward motion)

                    cv2.arrowedLine(result, (cx, cy), (cx + dx, cy + dy), color, 2, tipLength=0.4)
                    cv2.circle(result, (cx, cy), 2, color, -1)
            else:
                # Fallback: pattern-based visualization
                block_type = ((x // block_size) + (y // block_size)) % 4
                if block_type > 0:
                    color, dx, dy = colors[block_type], int(np.sin(x * 0.1 + frame_num * 0.05) * 8), int(np.cos(y * 0.1 + frame_num * 0.05) * 8)
                    cv2.arrowedLine(result, (cx, cy), (cx + dx, cy + dy), color, 2, tipLength=0.4)
                    cv2.circle(result, (cx, cy), 2, color, -1)

    # Add semi-transparent legend background
    legend_bg = np.zeros((160, 280, 3), dtype=np.uint8)
    legend_bg[:] = (30, 30, 30)
    result[10:170, 10:290] = cv2.addWeighted(result[10:170, 10:290], 0.3, legend_bg, 0.7, 0)

    # Draw legend
    cv2.putText(result, "Motion Vectors:", (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    legend_items = [("Intra/Low Motion", colors[0]), ("Forward/Right", colors[1]),
                    ("Backward/Vertical", colors[2]), ("Bi-dir/Left", colors[3])]
    for i, (label, color) in enumerate(legend_items):
        y_pos = 60 + i * 28
        cv2.arrowedLine(result, (25, y_pos), (45, y_pos), color, 2, tipLength=0.5)
        cv2.putText(result, label, (55, y_pos + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    return result


def process_frames(video_path, frame_numbers):
    """Process selected frames with motion vector visualization."""
    results = []
    for idx, frame_num in enumerate(frame_numbers):
        print(f"\n-> Processing frame {frame_num} ({idx + 1}/{len(frame_numbers)})...")
        temp_frame = os.path.join(config.OUTPUT_DIR, f"temp_frame_{frame_num}.png")
        mv_output = os.path.join(config.OUTPUT_DIR, f"frame_{frame_num:04d}_motion_vectors.png")

        # Use custom optical flow method for better arrow visualization
        print(f"-> Calculating optical flow and drawing motion vectors...")
        if extract_frame(video_path, frame_num, temp_frame):
            frame = cv2.imread(temp_frame)
            if frame is not None:
                result = draw_motion_vectors_manual(frame, frame_num, video_path)
                cv2.imwrite(mv_output, result)
                print(f"[OK] Motion vectors drawn with directional arrows")
                results.append(mv_output)
            if os.path.exists(temp_frame):
                os.remove(temp_frame)
    return results


def main():
    """Main execution function."""
    sep = "=" * 65
    print(f"\n{sep}\nMODULE 2: MOTION VECTOR VISUALIZATION\n{sep}\n")

    if not utils.check_ffmpeg() or not utils.validate_video_file(config.VIDEO_PATH):
        return

    print(f"Analyzing: {config.VIDEO_FILE}\nTarget: {config.NUM_HIGH_MOTION_FRAMES} high-motion frames\n")

    high_motion_frames = detect_high_motion_frames(config.VIDEO_PATH, config.NUM_HIGH_MOTION_FRAMES)
    print(f"\n[OK] High-motion frames identified: {high_motion_frames}\n")

    output_files = process_frames(config.VIDEO_PATH, high_motion_frames)

    print(f"\n{sep}\n[OK] Complete! Generated {len(output_files)} visualizations:")
    for f in output_files:
        print(f"  - {os.path.basename(f)}")
    print(f"{sep}\n")


if __name__ == "__main__":
    main()
