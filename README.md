# Universal High Quality Video Downloader

A tool to download videos from any supported platform in high quality using yt-dlp with optimized settings for VP9 to H.264 conversion.

## Features

- Downloads videos from thousands of supported platforms
- Converts VP9 codec to H.264 MP4 for better compatibility
- Supports highest available quality (up to 4K+ on supported platforms)
- Automatic audio/video merging
- Metadata embedding
- Progress tracking
- Batch downloading from text file
- Smart format selection for optimal quality

## Supported Platforms

**Popular Platforms:**
- 🎥 YouTube (including Shorts)
- 📸 Instagram (Reels, Posts, IGTV)
- 🎬 TikTok
- 🐦 Twitter/X
- 📘 Facebook (including Reels)
- 🎭 Vimeo
- 🎮 Twitch (VODs, Clips)
- 🤖 Reddit
- 💼 LinkedIn
- 📺 Dailymotion

**And thousands more!** See: `yt-dlp --list-extractors`

## Requirements

- `yt-dlp` - Video downloader
- `ffmpeg` - Video processing (required for VP9 → H.264 conversion)

### Installation

```bash
# Install yt-dlp
pip install yt-dlp

# Install ffmpeg (varies by OS)
# Ubuntu/Debian: sudo apt install ffmpeg
# macOS: brew install ffmpeg
# Windows: Download from https://ffmpeg.org/download.html
```

## Usage

### Single URL Download

#### Python Script

```bash
# Basic usage - any platform
python video_downloader.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
python video_downloader.py "https://www.instagram.com/reel/ABC123/"
python video_downloader.py "https://www.tiktok.com/@user/video/123456789"

# Custom output directory
python video_downloader.py -o ~/Downloads "https://vimeo.com/123456789"

# Show available formats
python video_downloader.py --info "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

#### Shell Script

```bash
# Basic usage - any platform
./video_download.sh "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
./video_download.sh "https://www.instagram.com/reel/ABC123/"
./video_download.sh "https://www.tiktok.com/@user/video/123456789"

# Custom output directory
./video_download.sh -o ~/Videos "https://vimeo.com/123456789"

# Show available formats
./video_download.sh --info "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

### Batch Download (Multiple URLs)

Both scripts support batch downloading from a text file:

1. **Create `video_urls.txt`** in the same directory:
   ```txt
   # My video downloads
   https://www.youtube.com/watch?v=dQw4w9WgXcQ
   https://www.instagram.com/reel/ABC123/
   https://www.tiktok.com/@user/video/123456789

   # Social media videos
   https://twitter.com/user/status/123456789
   https://vimeo.com/123456789
   ```

2. **Run without URL argument**:
   ```bash
   # Python script
   python video_downloader.py
   python video_downloader.py -o ~/Downloads/batch1

   # Shell script
   ./video_download.sh
   ./video_download.sh -o ~/Downloads/batch1
   ```

3. **Confirm when prompted**:
   ```
   📋 Found 5 URLs in 'video_urls.txt'
   🤔 Did you update the video_urls.txt file with new links to download videos? [Y/n]:
   ```
   - Press Enter or type 'y' to proceed
   - Type 'n' to cancel and update the file

**Batch Features**:
- ✅ Progress tracking (e.g., [2/5] Processing...)
- ✅ Success/failure counting
- ✅ Continues on individual failures
- ✅ Supports comments and empty lines
- ✅ URL validation

## Technical Details

Many platforms use VP9 codec by default, which isn't as widely supported as H.264. This tool:

1. Downloads the best available quality (up to 4K+ on supported platforms) by letting yt-dlp auto-select optimal video+audio streams
2. Merges separate video/audio streams using MKV container
3. Recodes the final output to MP4 with H.264 codec for maximum compatibility

**Important**: The tool does NOT specify `--format "best"` because that only selects the best *pre-merged* format. Instead, it lets yt-dlp automatically choose the highest quality video stream and audio stream, then merges them for optimal quality.

The equivalent manual yt-dlp command is:
```bash
yt-dlp --merge-output-format mkv --recode-video mp4 "VIDEO_URL"
```

**Platform Examples**:
- **YouTube**: 4K VP9 → H.264 conversion for compatibility
- **Instagram**: 1080p VP9 → H.264 conversion
- **TikTok**: Various codecs optimized to H.264
- **Twitter**: H.264 optimization and quality enhancement
- **Vimeo**: High-bitrate streams converted for compatibility

## Output Format

Downloaded videos are saved as:
```
{uploader} - {title} [{video_id}].mp4
```

Examples:
- `RickAstleyVEVO - Rick Astley - Never Gonna Give You Up [dQw4w9WgXcQ].mp4`
- `yorkshire.fossils - Amazing fossil discovery [DL7RbOnIkMy].mp4`
- `@cooluser - Epic TikTok video [123456789].mp4`

## Troubleshooting

### "ffmpeg not found" warning
Install ffmpeg to enable video conversion. Without it, you'll get VP9 videos that may not play in all devices.

### Slow download speeds
Some platforms may throttle download speeds. This is normal and varies by region/time.

### "No formats found" error
The video may be private, region-locked, or the URL may be incorrect. Ensure the content is publicly accessible and the URL is valid.

### "Unsupported URL" error
The platform might not be supported by yt-dlp. Check supported extractors with: `yt-dlp --list-extractors`

## Support

For issues with yt-dlp itself, check: https://github.com/yt-dlp/yt-dlp