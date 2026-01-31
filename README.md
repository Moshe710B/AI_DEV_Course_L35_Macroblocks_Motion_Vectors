# Video Compression Study Project

A comprehensive Python-based toolkit for analyzing and understanding video compression concepts, with a focus on DCT (Discrete Cosine Transform) and motion compensation in H.264/AVC encoding.

## Overview

This project provides hands-on exploration of video compression fundamentals through practical analysis and manipulation of MP4 video files. It includes tools to:

- Extract detailed video metadata and GOP structure
- Visualize motion vectors and macro blocks
- Generate test videos with overlays to study compression behavior
- Compare compression efficiency between original and modified videos

## Features

### Module 1: Video Information Extraction
- Extract comprehensive video metadata (resolution, codec, frame rate, etc.)
- Analyze GOP (Group of Pictures) structure
- Calculate frame type distribution (I/P/B frames)
- Generate bitrate distribution reports

### Module 2: Motion Vector Visualization
- Automatically detect high-motion frames
- Extract and visualize motion vectors using optical flow
- **Directional arrows** showing motion magnitude and direction
- Color-coded by motion type:
  - **Blue**: Intra/Low motion blocks
  - **Green**: Forward/Rightward motion
  - **Red**: Backward/Vertical motion
  - **Yellow**: Bi-directional/Leftward motion

**Example Output:**

![Motion Vector Visualization](outputs/frame_0145_motion_vectors.png)

*Motion vectors shown as colored arrows indicating direction and magnitude of movement between frames*

### Module 3: Overlay Generation
- Generate videos with moving square overlays
- Random movement patterns with edge bouncing
- Re-encode with H.264 using configurable parameters
- Log square positions for analysis

### Module 4: Comparative Analysis
- Compare original vs overlay videos
- Analyze compression efficiency differences
- Study impact of overlays on frame sizes and bitrate
- Generate detailed comparison reports

## Installation

### Prerequisites

#### 1. Python 3.10+
Ensure Python 3.10 or higher is installed:
```bash
python --version
```

#### 2. FFmpeg
**Windows:**
1. Download FFmpeg from [ffmpeg.org/download.html](https://ffmpeg.org/download.html)
2. Extract to a folder (e.g., `C:\ffmpeg`)
3. Add `C:\ffmpeg\bin` to your PATH environment variable
4. Verify installation:
   ```cmd
   ffmpeg -version
   ffprobe -version
   ```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

### Python Dependencies

Install required Python packages:
```bash
pip install -r requirements.txt
```

Or manually:
```bash
pip install opencv-python numpy matplotlib pandas tabulate
```

## Project Structure

```
L35 - FFMPEG/
│
├── Mall_Video.mp4                    # Your input video file
├── PRD_Video_Compression_Study.md    # Product Requirements Document
├── README.md                         # This file
├── requirements.txt                  # Python dependencies
│
├── config.py                         # Configuration parameters
├── utils.py                          # Shared utility functions
├── main.py                           # Main menu interface
│
├── extract_video_info.py             # Module 1
├── visualize_motion_vectors.py       # Module 2
├── generate_overlay_video.py         # Module 3
├── compare_compression.py            # Module 4
│
└── outputs/                          # Generated files
    ├── video_analysis_report.txt
    ├── Mall_Video_overlay.mp4
    ├── square_positions.json
    ├── comparison_report.txt
    └── frame_XXXX_motion_vectors.png
```

## Usage

### Interactive Menu (Recommended)

Run the main menu interface:
```bash
python main.py
```

You'll see:
```
=================================================================
               VIDEO COMPRESSION STUDY PROJECT
                    Main Menu Interface
=================================================================

Select an option:
  1. Extract Video Information
  2. Visualize Motion Vectors
  3. Generate Overlay Video
  4. Comparative Analysis
  5. Run Full Pipeline
  6. Exit
-----------------------------------------------------------------
```

### Running Individual Modules

**Module 1: Extract Video Information**
```bash
python extract_video_info.py
```
Outputs: `outputs/video_analysis_report.txt`

**Module 2: Visualize Motion Vectors**
```bash
python visualize_motion_vectors.py
```
Outputs: `outputs/frame_XXXX_motion_vectors.png` (5 frames)

**Module 3: Generate Overlay Video**
```bash
python generate_overlay_video.py
```
Outputs:
- `outputs/Mall_Video_overlay.mp4`
- `outputs/square_positions.json`

**Module 4: Comparative Analysis**
```bash
python compare_compression.py
```
Outputs: `outputs/comparison_report.txt`

### Full Pipeline

To run all modules in sequence:
```bash
python main.py
# Select option 5
```

This will:
1. Extract video information
2. Visualize motion vectors on high-motion frames
3. Generate overlay video with moving square
4. Compare compression metrics between original and overlay

## Configuration

Edit [config.py](config.py) to customize:

```python
# Motion vector visualization
NUM_HIGH_MOTION_FRAMES = 5        # Number of frames to visualize
MIN_FRAME_SPACING = 30            # Minimum spacing between frames

# Overlay parameters
SQUARE_SIZE = 50                  # Square size in pixels
SQUARE_COLOR = (0, 0, 255)        # BGR: Red
MIN_SPEED = 2                     # Minimum movement speed
MAX_SPEED = 8                     # Maximum movement speed

# Encoding settings
CODEC = "libx264"                 # Video codec
PRESET = "medium"                 # Encoding preset
CRF = 23                          # Constant Rate Factor (quality)
PIXEL_FORMAT = "yuv420p"          # Pixel format
```

## Output Examples

### Video Analysis Report
```
=================================================================
VIDEO COMPRESSION ANALYSIS REPORT
=================================================================
File: Mall_Video.mp4
=================================================================

1. BASIC VIDEO INFORMATION
-----------------------------------------------------------------
Parameter              | Value
-----------------------------------------------------------------
Resolution             | 1920x1080
Duration               | 30.5 seconds
Frame Rate             | 30 fps
Total Frames           | 915
Codec                  | H264
...

3. FRAME TYPE DISTRIBUTION
-----------------------------------------------------------------
Frame Type | Count | Percentage | Avg Size (KB) | Total Size (MB)
-----------------------------------------------------------------
I-Frame    | 31    | 3.4%       | 145.2         | 4.5
P-Frame    | 295   | 32.2%      | 28.3          | 8.3
B-Frame    | 589   | 64.4%      | 12.1          | 7.1
-----------------------------------------------------------------
```

### Comparison Report
```
=================================================================
COMPRESSION COMPARISON REPORT
=================================================================

4. AVERAGE FRAME SIZE COMPARISON
-----------------------------------------------------------------
Frame Type | Original (KB) | Overlay (KB) | Difference
-----------------------------------------------------------------
I-Frame    | 145.2         | 168.5        | +23.3 KB (+16.05%)
P-Frame    | 28.3          | 35.7         | +7.4 KB (+26.15%)
B-Frame    | 12.1          | 15.8         | +3.7 KB (+30.58%)
-----------------------------------------------------------------
```

## Learning Objectives

By completing this project, you will understand:

1. **GOP Structure**: How I/P/B frames are organized and their roles
2. **Bitrate Distribution**: Why different frame types have different sizes
3. **Motion Compensation**: How motion vectors reduce temporal redundancy
4. **Compression Impact**: How content changes affect encoding efficiency
5. **DCT Fundamentals**: Through observing macro block behavior
6. **Rate-Distortion Tradeoff**: Quality vs file size relationships

## Troubleshooting

### FFmpeg Not Found
```
✗ Error: FFmpeg not found. Please install FFmpeg first.
```
**Solution**: Install FFmpeg and ensure it's in your PATH (see Installation section)

### Video File Not Found
```
✗ Error: Video file not found: Mall_Video.mp4
```
**Solution**: Place your video file in the project directory and ensure it's named `Mall_Video.mp4`, or update `VIDEO_FILE` in `config.py`

### Module Import Errors
```
ModuleNotFoundError: No module named 'cv2'
```
**Solution**: Install missing dependencies:
```bash
pip install -r requirements.txt
```

### Motion Vector Extraction Issues
If `codecview` method fails, the tool will automatically fall back to simulated visualization. This is expected for some video codecs.

## Code Quality

- All Python files are < 200 lines
- PEP 8 compliant
- Fully documented with docstrings
- Modular and reusable design

## Future Enhancements

Possible extensions to this project:

- DCT coefficient visualization
- Quantization parameter (QP) analysis per macro block
- Support for other codecs (HEVC, VP9, AV1)
- Interactive HTML dashboard
- Real-time compression metrics
- Support for various video formats

## References

- [FFmpeg Documentation](https://ffmpeg.org/documentation.html)
- ITU-T Recommendation H.264: Advanced Video Coding
- Digital Image Processing (Gonzalez & Woods)
- Video Coding Standards (Iain Richardson)

## License

This is an educational project for self-study purposes.

## Author

Created for AI DEV Course - L35 FFMPEG Module
Study Focus: Image and Video Compression

---

**Happy Learning! 🎥📊**
