"""
Module 3: Overlay Generation & Encoding
Generates a new video with a moving square overlay to study compression impact.
"""

import cv2
import numpy as np
import json
import random
import os
import subprocess
import config
import utils


class RandomSquareMover:
    """Manages random movement of square across frames."""
    def __init__(self, frame_width, frame_height, square_size):
        self.width, self.height, self.size = frame_width, frame_height, square_size
        self.x, self.y = (frame_width - square_size) // 2, (frame_height - square_size) // 2
        self.dx = random.randint(config.MIN_SPEED, config.MAX_SPEED) * random.choice([-1, 1])
        self.dy = random.randint(config.MIN_SPEED, config.MAX_SPEED) * random.choice([-1, 1])
        self.frames_until_change = random.randint(config.DIRECTION_CHANGE_MIN, config.DIRECTION_CHANGE_MAX)

    def update_position(self):
        """Update square position and handle boundary bouncing."""
        self.x, self.y = self.x + self.dx, self.y + self.dy

        if self.x <= 0 or self.x + self.size >= self.width:
            self.dx, self.x = -self.dx, max(0, min(self.x, self.width - self.size))
        if self.y <= 0 or self.y + self.size >= self.height:
            self.dy, self.y = -self.dy, max(0, min(self.y, self.height - self.size))

        self.frames_until_change -= 1
        if self.frames_until_change <= 0:
            self.change_direction()

    def change_direction(self):
        """Randomly change movement direction."""
        self.dx = random.randint(config.MIN_SPEED, config.MAX_SPEED) * random.choice([-1, 1])
        self.dy = random.randint(config.MIN_SPEED, config.MAX_SPEED) * random.choice([-1, 1])
        self.frames_until_change = random.randint(config.DIRECTION_CHANGE_MIN, config.DIRECTION_CHANGE_MAX)

    def get_position(self):
        return self.x, self.y

    def get_direction_str(self):
        h = "E" if self.dx > 0 else "W" if self.dx < 0 else ""
        v = "S" if self.dy > 0 else "N" if self.dy < 0 else ""
        return v + h if v or h else "static"


def process_video_with_overlay(input_path, output_dir):
    """Process video and add moving square overlay."""
    cap = cv2.VideoCapture(input_path)
    width, height = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps, total_frames = cap.get(cv2.CAP_PROP_FPS), int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f"Video: {width}x{height} @ {fps} fps, {total_frames} frames")

    temp_dir = os.path.join(output_dir, "temp_frames")
    os.makedirs(temp_dir, exist_ok=True)

    mover = RandomSquareMover(width, height, config.SQUARE_SIZE)
    positions, frame_count = [], 0

    print("\n→ Processing frames with overlay...")
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        x, y = mover.get_position()
        cv2.rectangle(frame, (x, y), (x + config.SQUARE_SIZE, y + config.SQUARE_SIZE), config.SQUARE_COLOR, -1)
        cv2.putText(frame, f"Frame: {frame_count}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        cv2.imwrite(os.path.join(temp_dir, f"{frame_count:06d}.png"), frame)
        positions.append({"frame": frame_count, "x": x, "y": y, "direction": mover.get_direction_str()})

        mover.update_position()
        frame_count += 1
        if frame_count % 50 == 0:
            utils.print_progress(frame_count, total_frames, "Processing")

    utils.print_progress(total_frames, total_frames, "Processing")
    cap.release()
    return temp_dir, positions, fps


def encode_video(frame_dir, output_path, fps):
    """Encode frames to video using FFmpeg."""
    print("\n→ Encoding video...")
    cmd = ["ffmpeg", "-framerate", str(fps), "-i", os.path.join(frame_dir, "%06d.png"),
           "-c:v", config.CODEC, "-preset", config.PRESET, "-crf", str(config.CRF),
           "-pix_fmt", config.PIXEL_FORMAT, "-y", output_path]
    try:
        subprocess.run(cmd, capture_output=True, text=True, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Encoding failed: {e.stderr}")
        return False


def cleanup_temp_files(temp_dir):
    """Remove temporary frame files."""
    print("→ Cleaning up temporary files...")
    try:
        import shutil
        shutil.rmtree(temp_dir)
        print("✓ Cleanup complete")
    except Exception as e:
        print(f"Warning: Could not clean up temp files: {e}")


def save_positions_log(positions, output_path):
    """Save position log as JSON."""
    log_data = {"video": os.path.basename(config.OVERLAY_VIDEO), "square_size": config.SQUARE_SIZE,
                "total_frames": len(positions), "frames": positions}
    with open(output_path, "w") as f:
        json.dump(log_data, f, indent=2)


def main():
    """Main execution function."""
    sep = "=" * 65
    print(f"\n{sep}\nMODULE 3: OVERLAY GENERATION & ENCODING\n{sep}\n")

    if not utils.check_ffmpeg() or not utils.validate_video_file(config.VIDEO_PATH):
        return

    print(f"Input: {config.VIDEO_FILE}\nOutput: {os.path.basename(config.OVERLAY_VIDEO)}")
    print(f"Square: {config.SQUARE_SIZE}x{config.SQUARE_SIZE} pixels\n")

    temp_dir, positions, fps = process_video_with_overlay(config.VIDEO_PATH, config.OUTPUT_DIR)

    if encode_video(temp_dir, config.OVERLAY_VIDEO, fps):
        print("✓ Video encoded successfully")
        save_positions_log(positions, config.POSITIONS_LOG)
        print(f"✓ Position log saved: {os.path.basename(config.POSITIONS_LOG)}")
        cleanup_temp_files(temp_dir)

        print(f"\n{sep}\n✓ Complete! Output files:")
        print(f"  - {os.path.basename(config.OVERLAY_VIDEO)}\n  - {os.path.basename(config.POSITIONS_LOG)}")
        print(f"{sep}\n")
    else:
        print("✗ Video encoding failed")


if __name__ == "__main__":
    main()
