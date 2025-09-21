#!/usr/bin/env python3
"""
Universal High Quality Video Downloader

This script downloads videos from any supported platform using yt-dlp with optimal settings for quality.
Many platforms use VP9 codec by default, which this script converts to H.264 MP4 for better compatibility.
"""

import os
import sys
import subprocess
import argparse
import shutil
from pathlib import Path


def check_dependencies():
    """Check if required dependencies are installed."""
    missing_deps = []

    # Check for yt-dlp
    if not shutil.which('yt-dlp'):
        missing_deps.append('yt-dlp')

    # Check for ffmpeg (required for recoding)
    if not shutil.which('ffmpeg'):
        missing_deps.append('ffmpeg')

    if missing_deps:
        print("❌ Missing dependencies:")
        for dep in missing_deps:
            print(f"   - {dep}")
        print("\nInstallation instructions:")
        if 'yt-dlp' in missing_deps:
            print("   yt-dlp: pip install yt-dlp")
        if 'ffmpeg' in missing_deps:
            print("   ffmpeg: https://ffmpeg.org/download.html")
        return False

    print("✅ All dependencies found")
    return True


def get_video_info(url):
    """Get information about available formats for the video."""
    try:
        cmd = ['yt-dlp', '-F', url]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ Error getting video info: {e}")
        return None


def download_video(url, output_dir="./downloads", quality="best"):
    """
    Download video from any supported platform with high quality settings.

    Args:
        url: Video URL from any supported platform
        output_dir: Directory to save the video
        quality: Quality preference ('best', 'worst', or specific format)
    """

    if not check_dependencies():
        return False

    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Base command with platform-optimized settings
    # Note: No --format specified to let yt-dlp automatically choose best video+audio combination
    cmd = [
        'yt-dlp',
        # Output settings
        '--output', f'{output_dir}/%(uploader)s - %(title)s [%(id)s].%(ext)s',

        # Universal platform optimizations
        '--merge-output-format', 'mkv',  # Intermediate format for merging
        '--recode-video', 'mp4',         # Final format (converts VP9 to H.264)

        # Quality and compatibility settings
        '--embed-metadata',              # Embed video metadata
        '--add-metadata',                # Add metadata to file

        # Progress and error handling
        '--no-warnings',
        '--progress',

        # The URL
        url
    ]

    print(f"🔄 Downloading from: {url}")
    print(f"📁 Output directory: {output_dir}")
    print("⚙️  Processing with VP9 → H.264 conversion...")

    try:
        # Execute the download command
        result = subprocess.run(cmd, check=True)
        print("✅ Download completed successfully!")
        return True

    except subprocess.CalledProcessError as e:
        print(f"❌ Download failed: {e}")
        return False
    except KeyboardInterrupt:
        print("\n⚠️  Download interrupted by user")
        return False


def confirm_batch_download(urls_file, url_count):
    """Ask for confirmation to proceed with batch download."""
    print(f"📋 Found {url_count} URLs in '{urls_file}'")
    response = input("🤔 Did you update the video_urls.txt file with new links to download videos? [Y/n] ").strip()

    # Default to yes if empty response
    if not response:
        response = 'y'

    return response.lower() in ['y', 'yes']


def process_urls_file(output_dir, show_info_only):
    """Process URLs from the hardcoded file."""
    urls_file = "video_urls.txt"

    if not os.path.exists(urls_file):
        print(f"❌ File '{urls_file}' not found!")
        print(f"📝 Create '{urls_file}' in the current directory with one video URL per line.")
        print("📋 Example:")
        print("   # My video downloads")
        print("   https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        print("   https://www.instagram.com/reel/ABC123/")
        print("   https://www.tiktok.com/@user/video/123456789")
        sys.exit(1)

    # Read and validate URLs
    urls = []
    line_num = 0

    try:
        with open(urls_file, 'r', encoding='utf-8') as f:
            for line in f:
                line_num += 1
                line = line.strip()

                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue

                # Validate URL format
                if line.startswith(('http://', 'https://')):
                    urls.append(line)
                else:
                    print(f"⚠️  Line {line_num}: Invalid URL format - {line}")

    except Exception as e:
        print(f"❌ Error reading '{urls_file}': {e}")
        sys.exit(1)

    if not urls:
        print(f"❌ No valid URLs found in '{urls_file}'")
        sys.exit(1)

    # Ask for confirmation
    if not confirm_batch_download(urls_file, len(urls)):
        print(f"📝 Please update '{urls_file}' with your video URLs (one per line) and run the script again.")
        return

    # Process each URL
    success_count = 0
    failed_count = 0

    print(f"🚀 Starting batch download of {len(urls)} videos...")

    for i, url in enumerate(urls, 1):
        print(f"\n📥 [{i}/{len(urls)}] Processing: {url}")

        if show_info_only:
            info = get_video_info(url)
            if info:
                print(info)
        else:
            if download_video(url, output_dir):
                success_count += 1
                print(f"✅ [{i}/{len(urls)}] Download completed")
            else:
                failed_count += 1
                print(f"❌ [{i}/{len(urls)}] Download failed")

    print(f"\n📊 Batch download completed!")
    print(f"✅ Successfully downloaded: {success_count} videos")
    if failed_count > 0:
        print(f"⚠️  Failed downloads: {failed_count} videos")


def main():
    parser = argparse.ArgumentParser(
        description="Download videos from any supported platform in high quality with H.264 encoding",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single URL download
  %(prog)s "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  %(prog)s "https://www.instagram.com/reel/ABC123/"
  %(prog)s "https://www.tiktok.com/@user/video/123456789"
  %(prog)s -o ~/Downloads/videos "https://vimeo.com/123456789"
  %(prog)s --info "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

  # Batch download (reads from video_urls.txt)
  %(prog)s
  %(prog)s -o ~/Downloads/batch1

Batch Download:
  - If no URL is provided, script looks for 'video_urls.txt' in current directory
  - Format: one URL per line, comments start with #
  - Example video_urls.txt:
      # My video downloads
      https://www.youtube.com/watch?v=dQw4w9WgXcQ
      https://www.instagram.com/reel/ABC123/
      https://www.tiktok.com/@user/video/123456789

Supported Platforms:
  - YouTube, Instagram, TikTok, Twitter/X, Facebook, Vimeo
  - Twitch, Reddit, LinkedIn, Dailymotion, and thousands more
  - See: yt-dlp --list-extractors

Notes:
  - Videos are downloaded in best quality and converted to H.264 MP4
  - FFmpeg is required for video conversion and codec optimization
  - Supports up to highest available quality (4K+ on some platforms)
  - Batch downloads continue even if individual URLs fail
        """
    )

    parser.add_argument(
        'url',
        nargs='?',  # Make URL optional
        help='Video URL from any supported platform. If not provided, reads from video_urls.txt'
    )

    parser.add_argument(
        '-o', '--output',
        default='./downloads',
        help='Output directory (default: ./downloads)'
    )

    parser.add_argument(
        '-q', '--quality',
        default='best',
        help='Quality preference (default: best)'
    )

    parser.add_argument(
        '--info',
        action='store_true',
        help='Show available formats without downloading'
    )

    args = parser.parse_args()

    # Determine mode: single URL or batch processing
    if args.url is None:
        # Batch mode - process URLs from file
        process_urls_file(args.output, args.info)
    else:
        # Single URL mode - validate and process
        if not args.url.startswith(('http://', 'https://')):
            print("❌ Please provide a valid URL (must start with http:// or https://)")
            sys.exit(1)

        # Show format info if requested
        if args.info:
            print(f"📋 Available formats for: {args.url}")
            info = get_video_info(args.url)
            if info:
                print(info)
            else:
                print("❌ Could not retrieve format information")
            return

        # Download the video
        success = download_video(
            url=args.url,
            output_dir=args.output,
            quality=args.quality
        )

        if not success:
            sys.exit(1)


if __name__ == "__main__":
    main()