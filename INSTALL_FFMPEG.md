# FFmpeg Installation Guide for Windows

FFmpeg is not currently installed on your system. Follow these steps to install it:

## Method 1: Using winget (Recommended - Easiest)

If you have Windows 10/11 with winget (Windows Package Manager):

```cmd
winget install ffmpeg
```

After installation, close and reopen your terminal, then verify:
```cmd
ffmpeg -version
ffprobe -version
```

---

## Method 2: Manual Installation (Most Common)

### Step 1: Download FFmpeg

1. Go to: https://www.gyan.dev/ffmpeg/builds/
2. Download: **ffmpeg-release-essentials.zip** (under "Release Builds")
3. Extract the ZIP file to a permanent location (e.g., `C:\ffmpeg`)

### Step 2: Add FFmpeg to PATH

**Option A: Using System Properties (GUI)**

1. Right-click "This PC" or "My Computer" → Select "Properties"
2. Click "Advanced system settings" (on the left)
3. Click "Environment Variables" button
4. Under "System variables" (or "User variables"), find "Path"
5. Click "Edit"
6. Click "New"
7. Add the path to FFmpeg's bin folder: `C:\ffmpeg\bin`
8. Click "OK" on all windows
9. **Important**: Close and reopen any terminal windows

**Option B: Using Command Line (PowerShell as Administrator)**

```powershell
# Replace with your actual FFmpeg path
$ffmpegPath = "C:\ffmpeg\bin"

# Add to User PATH
[Environment]::SetEnvironmentVariable(
    "Path",
    [Environment]::GetEnvironmentVariable("Path", "User") + ";$ffmpegPath",
    "User"
)
```

### Step 3: Verify Installation

Open a **NEW** Command Prompt or PowerShell window and run:

```cmd
ffmpeg -version
```

You should see output like:
```
ffmpeg version 2024.xx.xx-git...
```

Also verify ffprobe:
```cmd
ffprobe -version
```

---

## Method 3: Using Chocolatey

If you have Chocolatey installed:

```cmd
choco install ffmpeg
```

---

## Method 4: Portable Installation (No PATH Required)

If you don't want to modify your PATH:

1. Download FFmpeg as described in Method 2
2. Extract to: `C:\Users\user\Desktop\Moshe H2 2024\AI DEV Course\L35 - FFMPEG\ffmpeg`
3. The executables will be in: `L35 - FFMPEG\ffmpeg\bin\`

Then, update [config.py](config.py) to use the local FFmpeg:

```python
import os

# Add FFmpeg to PATH programmatically
FFMPEG_BIN = os.path.join(BASE_DIR, "ffmpeg", "bin")
if os.path.exists(FFMPEG_BIN):
    os.environ["PATH"] = FFMPEG_BIN + os.pathsep + os.environ["PATH"]
```

---

## Troubleshooting

### "FFmpeg not found" after installation

**Solution**:
1. Make sure you added the `bin` folder to PATH, not the parent folder
2. Close ALL terminal windows and open a new one
3. Verify the PATH was updated:
   ```cmd
   echo %PATH%
   ```
   You should see your FFmpeg path in the output

### Permission denied during installation

**Solution**: Run Command Prompt or PowerShell as Administrator

### Download is very slow

**Solution**:
- Try alternative download site: https://github.com/BtbN/FFmpeg-Builds/releases
- Download: `ffmpeg-master-latest-win64-gpl.zip`

---

## Quick Verification After Installation

Run this command to test FFmpeg with a simple operation:

```cmd
cd "c:\Users\user\Desktop\Moshe H2 2024\AI DEV Course\L35 - FFMPEG"
ffmpeg -i Mall_Video.mp4 -frames:v 1 test_frame.png
```

If successful, you'll see a `test_frame.png` file created.

---

## Ready to Use the Project?

Once FFmpeg is installed and verified, run:

```cmd
cd "c:\Users\user\Desktop\Moshe H2 2024\AI DEV Course\L35 - FFMPEG"
python main.py
```

The program will automatically detect FFmpeg and you can start analyzing your video!

---

## Need Help?

If you encounter issues:
1. Check that both `ffmpeg.exe` and `ffprobe.exe` are in your PATH
2. Make sure you restarted your terminal after PATH changes
3. Try running `where ffmpeg` to see if Windows can find it
4. Ensure you have Administrator rights if modifying System PATH

---

**Once installed, proceed to run the project using:**
```cmd
python main.py
```
