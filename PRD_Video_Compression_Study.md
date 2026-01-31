# Product Requirements Document (PRD)
## Video Compression Analysis & Manipulation Project

**Version:** 1.0
**Date:** 2026-01-31
**Target Video:** Mall_Video.mp4
**Study Focus:** DCT (Discrete Cosine Transform) and Video Compression Fundamentals

---

## 1. Project Overview

### 1.1 Purpose
This is a self-study project designed to understand video compression concepts, specifically focusing on:
- GOP (Group of Pictures) structure
- Frame types (I, P, B frames) and their characteristics
- Motion vectors and macro blocks
- Impact of overlaid objects on compression behavior
- DCT-based compression fundamentals

### 1.2 Success Criteria
- Successfully extract and analyze all compression-related metadata from Mall_Video.mp4
- Visualize motion vectors on high-motion frames with color-coded macro blocks
- Generate a new encoded video with moving overlays to study compression impact
- Deliver comprehensive text-based report with tabular data
- All Python modules < 200 lines each
- Modular architecture with main menu interface

---

## 2. Technical Requirements

### 2.1 Prerequisites
- **Python Version:** 3.10+
- **Required Libraries:**
  - opencv-python (cv2)
  - numpy
  - matplotlib
  - pandas
  - subprocess (standard library)
  - json (standard library)
  - argparse (standard library)

- **External Tools:**
  - FFmpeg (with ffprobe)
  - FFmpeg must be compiled with `--enable-debug` for motion vector extraction

### 2.2 Installation Notes
```bash
# Install Python dependencies
pip install opencv-python numpy matplotlib pandas tabulate

# FFmpeg installation (platform-specific)
# Windows: Download from https://ffmpeg.org/download.html
# Linux: sudo apt-get install ffmpeg
# macOS: brew install ffmpeg
```

---

## 3. Functional Requirements

### 3.1 Module 1: Video Information Extraction
**File:** `extract_video_info.py`

**Inputs:**
- Path to Mall_Video.mp4

**Outputs:**
- Text report with tables containing:
  - **Basic Info:** Resolution, duration, codec, pixel format, frame rate
  - **GOP Structure:** GOP size, pattern (e.g., IBBPBBPBBP)
  - **Frame Analysis Table:**
    - Total I-frames, P-frames, B-frames
    - Count and percentage of each frame type
  - **Bitrate Distribution Table:**
    - Average bitrate per frame type (I/P/B)
    - Min/max/mean frame sizes in bytes
    - Bitrate distribution chart (text-based or saved as image)

**Key Functions:**
- `extract_metadata()`: Use ffprobe to get stream info
- `analyze_frames()`: Parse all frames to identify types
- `calculate_gop_structure()`: Determine GOP pattern and size
- `compute_bitrate_distribution()`: Calculate bitrate stats per frame type
- `generate_report()`: Format and save text report

**FFmpeg Commands:**
```bash
# Get stream metadata
ffprobe -v error -show_streams -of json input.mp4

# Get all frame information
ffprobe -v error -show_frames -of json input.mp4
```

---

### 3.2 Module 2: Motion Vector Visualization
**File:** `visualize_motion_vectors.py`

**Inputs:**
- Path to Mall_Video.mp4
- Number of high-motion frames to process (default: 5)

**Outputs:**
- Selected frames with motion vectors overlaid
- Color-coded macro blocks:
  - **Blue:** Intra-coded (no motion vector)
  - **Green:** Forward predicted (P-frame MVs)
  - **Red:** Backward predicted (B-frame MVs)
  - **Yellow:** Bi-directional predicted
- Saved as PNG files: `frame_XXXX_motion_vectors.png`

**Key Functions:**
- `detect_high_motion_frames()`: Calculate motion score per frame
- `extract_motion_vectors()`: Use ffmpeg debug mode to extract MVs
- `parse_motion_data()`: Parse MV data from ffmpeg output
- `draw_macro_blocks()`: Overlay colored blocks on frames
- `draw_motion_vectors()`: Draw arrows representing MVs

**FFmpeg Commands:**
```bash
# Extract motion vectors (requires debug build)
ffmpeg -flags2 +export_mvs -i input.mp4 -vf codecview=mv=pf+bf+bb output.mp4

# Alternative: Use debug output
ffmpeg -debug vis_mb_type -i input.mp4 -f null - 2>&1
```

**Motion Detection Algorithm:**
- Calculate frame difference (consecutive frames)
- Select frames with highest mean absolute difference
- Minimum 1-second spacing between selected frames

---

### 3.3 Module 3: Overlay Generation & Encoding
**File:** `generate_overlay_video.py`

**Inputs:**
- Path to Mall_Video.mp4
- Square size (pixels, default: 50x50)
- Movement speed (pixels per frame, default: random 2-8)

**Outputs:**
- New video: `Mall_Video_overlay.mp4`
- Video with red square moving randomly across frames
- Same codec/settings as original
- Text log of square positions per frame

**Key Functions:**
- `generate_random_path()`: Create random movement trajectory
- `draw_square_on_frame()`: Overlay square on frame
- `encode_video()`: Re-encode with FFmpeg using H.264
- `save_position_log()`: Record square coordinates

**Square Movement Logic:**
- Start at center of frame
- Random direction change every 10-30 frames
- Bounce off edges
- Keep square fully visible within frame bounds

**FFmpeg Encoding:**
```bash
# Re-encode with specific settings to maintain comparability
ffmpeg -i processed_frames/%04d.png -c:v libx264 -preset medium \
  -crf 23 -pix_fmt yuv420p output.mp4
```

---

### 3.4 Module 4: Comparative Analysis
**File:** `compare_compression.py`

**Inputs:**
- Original: Mall_Video.mp4
- Modified: Mall_Video_overlay.mp4

**Outputs:**
- Comparison report showing:
  - **Table 1:** Bitrate changes (original vs overlay)
  - **Table 2:** Frame type distribution changes
  - **Table 3:** Average motion vector magnitude changes
  - **Table 4:** Compression ratio comparison
- Analysis of how overlay affects compression efficiency

**Key Metrics:**
- File size difference
- Bitrate per frame type
- Motion vector density increase
- GOP structure changes (if any)

---

### 3.5 Module 5: Main Menu Interface
**File:** `main.py`

**Functionality:**
- Interactive CLI menu
- Options:
  1. Extract Video Information
  2. Visualize Motion Vectors
  3. Generate Overlay Video
  4. Comparative Analysis
  5. Run Full Pipeline
  6. Exit

**Features:**
- Input validation
- Progress indicators
- Error handling
- Output file management

---

## 4. Data Specifications

### 4.1 Output Report Structure

**File:** `video_analysis_report.txt`

```
=================================================================
VIDEO COMPRESSION ANALYSIS REPORT
=================================================================
File: Mall_Video.mp4
Analysis Date: 2026-01-31
=================================================================

1. BASIC VIDEO INFORMATION
-----------------------------------------------------------------
Parameter              | Value
-----------------------------------------------------------------
Resolution             | 1920x1080
Duration               | 30.5 seconds
Frame Rate             | 30 fps
Total Frames           | 915
Codec                  | H.264 (AVC)
Pixel Format           | yuv420p
File Size              | 12.5 MB
Average Bitrate        | 3.2 Mbps
-----------------------------------------------------------------

2. GOP STRUCTURE
-----------------------------------------------------------------
GOP Size               | 30 frames
GOP Pattern            | IBBPBBPBBPBBPBBPBBPBBPBBPBBPBBPBBI
I-Frame Interval       | Every 30 frames (1 second)
-----------------------------------------------------------------

3. FRAME TYPE DISTRIBUTION
-----------------------------------------------------------------
Frame Type | Count | Percentage | Avg Size (KB) | Total Size (MB)
-----------------------------------------------------------------
I-Frame    | 31    | 3.4%       | 145.2         | 4.5
P-Frame    | 295   | 32.2%      | 28.3          | 8.3
B-Frame    | 589   | 64.4%      | 12.1          | 7.1
-----------------------------------------------------------------

4. BITRATE DISTRIBUTION
-----------------------------------------------------------------
Frame Type | Min (Kbps) | Max (Kbps) | Mean (Kbps) | Std Dev
-----------------------------------------------------------------
I-Frame    | 2500       | 5800       | 3850        | 650
P-Frame    | 800        | 2200       | 1250        | 320
B-Frame    | 200        | 1500       | 680         | 280
-----------------------------------------------------------------

5. MOTION VECTOR ANALYSIS
-----------------------------------------------------------------
High-Motion Frames: [45, 156, 289, 432, 678]
Average MV Magnitude: 8.2 pixels
Max MV Magnitude: 45.3 pixels
Macro Blocks Analyzed: 8160 per frame
-----------------------------------------------------------------
```

### 4.2 Position Log Format
**File:** `square_positions.json`

```json
{
  "video": "Mall_Video_overlay.mp4",
  "square_size": 50,
  "frames": [
    {"frame": 0, "x": 960, "y": 540, "direction": "random"},
    {"frame": 1, "x": 965, "y": 543, "direction": "SE"},
    ...
  ]
}
```

---

## 5. Technical Constraints

### 5.1 Code Quality
- **Line Limit:** Each Python file ≤ 200 lines
- **Style:** PEP 8 compliant
- **Documentation:** Docstrings for all functions
- **Error Handling:** Graceful failures with informative messages

### 5.2 Performance
- Process videos efficiently (no unnecessary re-encoding)
- Use numpy vectorization where possible
- Memory-efficient frame processing (avoid loading entire video)

### 5.3 Modularity
- Each module runs independently
- Shared utilities in `utils.py` (< 200 lines)
- Configuration in `config.py` for default parameters

---

## 6. Project Structure

```
L35 - FFMPEG/
│
├── Mall_Video.mp4                    # Original video
├── PRD_Video_Compression_Study.md    # This document
│
├── main.py                           # Main menu interface
├── config.py                         # Configuration parameters
├── utils.py                          # Shared utility functions
│
├── extract_video_info.py             # Module 1
├── visualize_motion_vectors.py       # Module 2
├── generate_overlay_video.py         # Module 3
├── compare_compression.py            # Module 4
│
├── outputs/                          # Generated outputs
│   ├── video_analysis_report.txt
│   ├── Mall_Video_overlay.mp4
│   ├── square_positions.json
│   ├── frame_0045_motion_vectors.png
│   ├── frame_0156_motion_vectors.png
│   └── comparison_report.txt
│
└── requirements.txt                  # Python dependencies
```

---

## 7. Implementation Phases

### Phase 1: Setup & Module 1 (Video Info Extraction)
- Setup project structure
- Install dependencies
- Implement basic info extraction
- Test with Mall_Video.mp4

### Phase 2: Module 2 (Motion Vector Visualization)
- Implement motion detection
- Extract and parse motion vectors
- Color-code macro blocks
- Save visualizations

### Phase 3: Module 3 (Overlay Generation)
- Implement random movement logic
- Process frames with overlay
- Re-encode video
- Log positions

### Phase 4: Module 4 (Comparative Analysis)
- Extract metrics from both videos
- Calculate differences
- Generate comparison report

### Phase 5: Integration & Menu
- Create main.py menu
- Integrate all modules
- Add full pipeline option
- Testing and debugging

---

## 8. Learning Outcomes

By completing this project, you will understand:

1. **GOP Structure:** How I/P/B frames are organized and why
2. **Bitrate Distribution:** Why I-frames are larger than P/B frames
3. **Motion Compensation:** How motion vectors reduce redundancy
4. **Compression Impact:** How overlays affect encoding efficiency
5. **DCT Fundamentals:** Through observing macro block behavior
6. **Rate-Distortion Tradeoff:** By comparing original vs overlay quality/size

---

## 9. Deliverables Checklist

- [ ] All 5 Python modules (each < 200 lines)
- [ ] Main menu interface working
- [ ] Video analysis report (text + tables)
- [ ] Motion vector visualizations (≥5 frames)
- [ ] Overlay video generated (Mall_Video_overlay.mp4)
- [ ] Comparison report
- [ ] Position log (JSON)
- [ ] requirements.txt
- [ ] README with usage instructions

---

## 10. Future Enhancements (Optional)

- DCT coefficient visualization
- Quantization parameter (QP) per macro block
- Interactive frame selector
- HTML dashboard with charts
- Support for other codecs (HEVC, VP9)
- Real-time compression metrics during encoding

---

## 11. References & Resources

- **FFmpeg Documentation:** https://ffmpeg.org/documentation.html
- **H.264 Specification:** ITU-T Recommendation H.264
- **DCT Tutorial:** Digital Image Processing (Gonzalez & Woods)
- **Motion Estimation:** Video Coding Standards (Iain Richardson)

---

**End of PRD**
