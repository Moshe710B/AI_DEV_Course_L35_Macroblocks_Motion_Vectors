"""
Main Menu Interface for Video Compression Study Project
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config, utils, extract_video_info, visualize_motion_vectors, generate_overlay_video, compare_compression


def print_banner():
    """Print application banner."""
    sep = "=" * 65
    print(f"\n{sep}\n{' ' * 15}VIDEO COMPRESSION STUDY PROJECT\n{' ' * 20}Main Menu Interface\n{sep}")


def print_menu():
    """Print main menu options."""
    print("\nSelect an option:\n  1. Extract Video Information\n  2. Visualize Motion Vectors")
    print("  3. Generate Overlay Video\n  4. Comparative Analysis\n  5. Run Full Pipeline\n  6. Exit")
    print("-" * 65)


def check_prerequisites():
    """Check if FFmpeg is installed."""
    if not utils.check_ffmpeg():
        ex = "!" * 65
        print(f"\n{ex}\nWARNING: FFmpeg not detected!\n{ex}\n\nFFmpeg is required to run this application.")
        print("\nInstallation instructions:\n  Windows: Download from https://ffmpeg.org/download.html")
        print("           Add to PATH environment variable\n  Linux:   sudo apt-get install ffmpeg")
        print("  macOS:   brew install ffmpeg\n\nAfter installation, restart this program.\n" + "=" * 65 + "\n")
        return False

    if not utils.validate_video_file(config.VIDEO_PATH):
        print(f"\n✗ Video file not found: {config.VIDEO_PATH}\nPlease ensure Mall_Video.mp4 is in the project directory.")
        return False
    return True


def run_module(module, name):
    """Run a module and handle errors."""
    try:
        module.main()
        input("\nPress Enter to continue...")
    except Exception as e:
        print(f"\n✗ Error running {name}: {e}")
        input("\nPress Enter to continue...")


def run_full_pipeline():
    """Run all modules in sequence."""
    sep, div = "=" * 65, "─" * 65
    print(f"\n{sep}\nRUNNING FULL PIPELINE\n{sep}")
    print("\nThis will run all modules in sequence:\n  1. Extract Video Information")
    print("  2. Visualize Motion Vectors\n  3. Generate Overlay Video\n  4. Comparative Analysis")
    print("\nThis may take several minutes depending on video length.")

    if input("\nContinue? (y/n): ").strip().lower() != 'y':
        print("Pipeline cancelled.")
        return input("\nPress Enter to continue...")

    try:
        modules = [
            (extract_video_info, "Extracting Video Information"),
            (visualize_motion_vectors, "Visualizing Motion Vectors"),
            (generate_overlay_video, "Generating Overlay Video"),
            (compare_compression, "Comparative Analysis")
        ]

        for i, (module, title) in enumerate(modules, 1):
            print(f"\n{div}\nSTEP {i}/4: {title}\n{div}")
            module.main()

        print(f"\n{sep}\nFULL PIPELINE COMPLETE!\n{sep}")
        print("\nGenerated files:")
        for f in [config.REPORT_FILE, config.OVERLAY_VIDEO, config.POSITIONS_LOG, config.COMPARISON_REPORT]:
            print(f"  - {f}")
        print(f"  - Motion vector visualizations in {config.OUTPUT_DIR}\n{sep}")
        input("\nPress Enter to continue...")

    except Exception as e:
        print(f"\n✗ Error running pipeline: {e}")
        input("\nPress Enter to continue...")


def main():
    """Main program loop."""
    print_banner()

    if not check_prerequisites():
        sys.exit(1)

    print(f"\n✓ FFmpeg detected\n✓ Video file found: {config.VIDEO_FILE}\n✓ Output directory: {config.OUTPUT_DIR}")

    modules = {
        '1': (extract_video_info, "Module 1"),
        '2': (visualize_motion_vectors, "Module 2"),
        '3': (generate_overlay_video, "Module 3"),
        '4': (compare_compression, "Module 4"),
    }

    while True:
        print_menu()
        try:
            choice = input("\nEnter your choice (1-6): ").strip()

            if choice == '5':
                run_full_pipeline()
            elif choice == '6':
                print("\n" + "=" * 65)
                print("Thank you for using Video Compression Study Project!")
                print("=" * 65 + "\n")
                sys.exit(0)
            elif choice in modules:
                run_module(*modules[choice])
            else:
                print("\n✗ Invalid choice. Please enter a number between 1 and 6.")
                input("\nPress Enter to continue...")

        except KeyboardInterrupt:
            print("\n\n" + "=" * 65 + "\nProgram interrupted by user.\n" + "=" * 65 + "\n")
            sys.exit(0)
        except Exception as e:
            print(f"\n✗ Unexpected error: {e}")
            input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
