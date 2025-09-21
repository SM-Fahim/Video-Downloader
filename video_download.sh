#!/bin/bash

# Universal High Quality Video Downloader
# Simple shell script wrapper for yt-dlp with quality optimizations for all platforms

set -euo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Check dependencies
check_dependencies() {
    print_status "Checking dependencies..."

    if ! command -v yt-dlp &> /dev/null; then
        print_error "yt-dlp is not installed. Install with: pip install yt-dlp"
        exit 1
    fi

    if ! command -v ffmpeg &> /dev/null; then
        print_warning "ffmpeg not found. Video conversion may not work properly."
        print_warning "Install ffmpeg for best results: https://ffmpeg.org/download.html"
    fi

    print_success "Dependencies check completed"
}

# Show usage information
show_usage() {
    cat << EOF
Usage: $0 [OPTIONS] [video_url]

OPTIONS:
    -o, --output DIR    Output directory (default: ./downloads)
    -i, --info          Show available formats without downloading
    -h, --help          Show this help message

EXAMPLES:
    # Single URL download
    $0 "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    $0 "https://www.instagram.com/reel/ABC123/"
    $0 "https://www.tiktok.com/@user/video/123456789"
    $0 -o ~/Videos "https://vimeo.com/123456789"
    $0 --info "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

    # Batch download (reads from video_urls.txt)
    $0
    $0 -o ~/Downloads/batch1

BATCH DOWNLOAD:
    - If no URL is provided, script looks for 'video_urls.txt' in current directory
    - Format: one URL per line, comments start with #
    - Example video_urls.txt:
        # My video downloads
        https://www.youtube.com/watch?v=dQw4w9WgXcQ
        https://www.instagram.com/reel/ABC123/
        https://www.tiktok.com/@user/video/123456789

        # Social media videos
        https://twitter.com/user/status/123456789
        https://vimeo.com/123456789

SUPPORTED PLATFORMS:
    - YouTube, Instagram, TikTok, Twitter/X, Facebook, Vimeo
    - Twitch, Reddit, LinkedIn, Dailymotion, and thousands more
    - See: yt-dlp --list-extractors

NOTES:
    - Videos are automatically converted to H.264 MP4 for compatibility
    - Supports up to highest available quality (4K+ on some platforms)
    - FFmpeg is required for optimal video conversion and quality
    - Batch downloads continue even if individual URLs fail
EOF
}

# Download video from any supported platform
download_video() {
    local url="$1"
    local output_dir="$2"

    print_status "Starting download from: $url"
    print_status "Output directory: $output_dir"

    # Create output directory if it doesn't exist
    mkdir -p "$output_dir"

    # Optimized yt-dlp command for any platform
    # Note: No --format specified to let yt-dlp choose best video+audio combination
    yt-dlp \
        --output "$output_dir/%(uploader)s - %(title)s [%(id)s].%(ext)s" \
        --merge-output-format mkv \
        --recode-video mp4 \
        --embed-metadata \
        --add-metadata \
        --progress \
        "$url"

    print_success "Download completed successfully!"
}

# Show video information
show_info() {
    local url="$1"

    print_status "Getting format information for: $url"
    yt-dlp -F "$url"
}

# Ask for confirmation to proceed with batch download
confirm_batch_download() {
    local urls_file="$1"
    local url_count="$2"

    echo -e "${BLUE}Found $url_count URLs in '$urls_file'${NC}"
    echo -n -e "${YELLOW}Did you update the video_urls.txt file with new links to download videos? [Y/n]${NC} "
    read -r response

    # Default to yes if empty response
    response=${response:-y}

    case "$response" in
        [yY][eE][sS]|[yY]|"")
            return 0
            ;;
        *)
            print_status "Please update '$urls_file' with your video URLs (one per line) and run the script again."
            return 1
            ;;
    esac
}

# Process URLs from file
process_urls_file() {
    local urls_file="video_urls.txt"
    local output_dir="$1"
    local show_info_only="$2"

    if [[ ! -f "$urls_file" ]]; then
        print_error "File '$urls_file' not found!"
        print_status "Create '$urls_file' in the current directory with one video URL per line."
        print_status "Example:"
        echo "  # My video downloads"
        echo "  https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        echo "  https://www.instagram.com/reel/ABC123/"
        echo "  https://www.tiktok.com/@user/video/123456789"
        exit 1
    fi

    # Read and count valid URLs
    local urls=()
    local line_num=0

    print_status "Reading URLs from '$urls_file'..."

    # Read all lines into an array
    local all_lines=()
    mapfile -t all_lines < "$urls_file"
    print_status "Read ${#all_lines[@]} lines from file"

    # Process each line (disable strict mode temporarily for robustness)
    set +e
    for line in "${all_lines[@]}"; do
        ((line_num++))

        # Skip empty lines and comments
        [[ -z "$line" || "$line" =~ ^[[:space:]]*# ]] && continue

        # Remove leading/trailing whitespace
        line=$(echo "$line" | xargs 2>/dev/null || echo "$line")

        # Skip if line is empty after trimming
        [[ -z "$line" ]] && continue

        # Validate URL format (basic check for http/https)
        if [[ "$line" =~ ^https?:// ]]; then
            urls+=("$line")
            # Remove verbose output for now
        else
            print_warning "Line $line_num: Invalid URL format - $line"
        fi
    done
    set -e

    print_status "Processed ${#urls[@]} valid URLs"

    if [[ ${#urls[@]} -eq 0 ]]; then
        print_error "No valid URLs found in '$urls_file'"
        exit 1
    fi

    # Ask for confirmation
    if ! confirm_batch_download "$urls_file" "${#urls[@]}"; then
        exit 0
    fi

    # Process each URL
    local success_count=0
    local failed_count=0

    print_status "Starting batch download of ${#urls[@]} videos..."

    for i in "${!urls[@]}"; do
        local current=$((i + 1))
        local url="${urls[i]}"

        echo
        print_status "[$current/${#urls[@]}] Processing: $url"

        if [[ "$show_info_only" == true ]]; then
            show_info "$url"
        else
            if download_video "$url" "$output_dir"; then
                ((success_count++))
                print_success "[$current/${#urls[@]}] Download completed"
            else
                ((failed_count++))
                print_error "[$current/${#urls[@]}] Download failed"
            fi
        fi
    done

    echo
    print_status "Batch download completed!"
    print_success "Successfully downloaded: $success_count videos"
    [[ $failed_count -gt 0 ]] && print_warning "Failed downloads: $failed_count videos"
}

# Main function
main() {
    local output_dir="./downloads"
    local show_info_only=false
    local url=""

    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -o|--output)
                output_dir="$2"
                shift 2
                ;;
            -i|--info)
                show_info_only=true
                shift
                ;;
            -h|--help)
                show_usage
                exit 0
                ;;
            -*)
                print_error "Unknown option: $1"
                show_usage
                exit 1
                ;;
            *)
                if [[ -z "$url" ]]; then
                    url="$1"
                else
                    print_error "Multiple URLs not supported"
                    exit 1
                fi
                shift
                ;;
        esac
    done

    # Check dependencies first
    check_dependencies

    # Determine mode: single URL or batch processing
    if [[ -z "$url" ]]; then
        # Batch mode - process URLs from file
        process_urls_file "$output_dir" "$show_info_only"
    else
        # Single URL mode - validate and process
        if [[ ! "$url" =~ ^https?:// ]]; then
            print_error "Please provide a valid URL (must start with http:// or https://)"
            exit 1
        fi

        # Execute requested action
        if [[ "$show_info_only" == true ]]; then
            show_info "$url"
        else
            download_video "$url" "$output_dir"
        fi
    fi
}

# Run main function
main "$@"