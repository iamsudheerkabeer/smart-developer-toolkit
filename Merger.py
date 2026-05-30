import os
import sys
import datetime
from collections import defaultdict

# ==============================================================================
# 🚀 SMART PROJECT MERGER & ANALYZER
# ==============================================================================
# Developer : Sudheer Kabeer
# Website   : https://www.sudheer.xyz
# Phone     : +91 9020645214
# Version   : 2.0 (Pro Edition)
# Purpose   : Scans a project directory, intelligently filters files, and merges 
#             the source code into a single AI-friendly text report.
# ==============================================================================

# --- CONFIGURATION ---

# Default target directory to scan (can be changed interactively)
DEFAULT_ROOT_DIR = './video.newskerala.net'

# Output directory for the merged reports
OUTPUT_FOLDER = 'merged_reports'

# Maximum allowed file size in Megabytes (MB). Files larger than this are skipped.
MAX_FILE_SIZE_MB = 2.0  

# Supported text-based extensions to include in the source code report
INCLUDE_EXTENSIONS = {'.php', '.js', '.css', '.html', '.txt', '.md', '.json', '.py', '.sql'}

# Image extensions to catalog (paths only, no content extraction)
IMAGE_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.ico', '.svg'}

# System and dependency folders to completely ignore (Improves scan speed)
IGNORED_FOLDER_NAMES = {'__pycache__', 'node_modules', '.git', 'old', OUTPUT_FOLDER, 'log', 'fonts', 'vendor', '.vscode'}

# Specific paths or keywords in paths to skip
SKIP_PATH_PARTIAL = [
    '/data/profiles', '/data/master_backup', '/data/instances',
    'instance/data/error-logs'
]

# Limit for the recently modified files summary
RECENT_FILES_LIMIT = 20  

# --- TERMINAL COLORS ---
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'

def print_banner():
    """Displays the developer branding and tool banner."""
    os.system('cls' if os.name == 'nt' else 'clear')
    print(f"{Colors.OKCYAN}{Colors.BOLD}")
    print("======================================================")
    print("      🧩 SMART PROJECT MERGER & ANALYZER v2.0       ")
    print("======================================================")
    print(f" Developer : Sudheer Kabeer")
    print(f" Website   : https://www.sudheer.xyz")
    print(f" Contact   : +91 9020645214")
    print(f"======================================================{Colors.ENDC}\n")

def get_ist_now():
    """Calculates and returns current time in Indian Standard Time (IST)."""
    return datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)

def is_file_allowed(filepath, filename):
    """
    Smart filtering logic: Checks if a file should be included based on size, 
    minification, and extension.
    """
    # Skip minified CSS and JS files as they are unreadable and bloat the report
    if filename.endswith('.min.js') or filename.endswith('.min.css'):
        return False, "Skipped (Minified File)"

    # Check file size
    try:
        file_size_mb = os.path.getsize(filepath) / (1024 * 1024)
        if file_size_mb > MAX_FILE_SIZE_MB:
            return False, f"Skipped (Too Large: {file_size_mb:.2f} MB)"
    except Exception as e:
        return False, f"Error checking size: {e}"

    return True, "Allowed"

def generate_report():
    """Main execution function that handles scanning, streaming, and reporting."""
    print_banner()

    # --- 1. Interactive Setup ---
    target_dir = input(f"📁 Enter directory to scan [Default: {DEFAULT_ROOT_DIR}]: ").strip()
    if not target_dir:
        target_dir = DEFAULT_ROOT_DIR

    if not os.path.exists(target_dir):
        print(f"{Colors.FAIL}❌ Error: Directory '{target_dir}' does not exist!{Colors.ENDC}")
        sys.exit(1)

    filename_input = input("📄 Enter output filename (Leave blank for auto-generation): ").strip()
    
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)
        print(f"{Colors.OKGREEN}📁 Created output directory: {OUTPUT_FOLDER}{Colors.ENDC}")

    ist_now = get_ist_now()
    timestamp = ist_now.strftime('%Y%m%d_%H%M%S')
    
    if filename_input:
        safe_name = filename_input.replace('/', '_').replace('\\', '_')
        output_file = os.path.join(OUTPUT_FOLDER, f"{safe_name}_{timestamp}.txt")
    else:
        output_file = os.path.join(OUTPUT_FOLDER, f"project_merge_{timestamp}.txt")

    # --- 2. Initialization ---
    file_count = 0
    image_count = 0
    folder_count = 0
    file_type_counts = defaultdict(int)
    found_images = []
    recent_modifications = []
    
    print(f"\n{Colors.WARNING}⏳ Starting deep scan in '{target_dir}'...{Colors.ENDC}\n")
    start_time = get_ist_now()

    # --- 3. Streaming Write (Memory Optimization) ---
    # We open the file and write directly. This prevents RAM overload.
    try:
        with open(output_file, 'w', encoding='utf-8') as out_f:
            
            # Write Header
            out_f.write(f"==============================================================\n")
            out_f.write(f"🧩 PROJECT MERGE & ANALYSIS REPORT\n")
            out_f.write(f"==============================================================\n")
            out_f.write(f"Developer : Sudheer Kabeer (sudheer.xyz | +91 9020645214)\n")
            out_f.write(f"Generated : {start_time.strftime('%Y-%m-%d %H:%M:%S')} (IST)\n")
            out_f.write(f"Target Dir: {os.path.abspath(target_dir)}\n")
            out_f.write(f"==============================================================\n\n")

            out_f.write("<<< SOURCE CODE SECTION >>>\n\n")

            # Deep directory traversal
            for dirpath, dirnames, filenames in os.walk(target_dir):
                # In-place removal of ignored folders
                dirnames[:] = [d for d in dirnames if d not in IGNORED_FOLDER_NAMES]
                
                normalized_path = dirpath.replace('\\', '/')
                if any(skip in normalized_path for skip in SKIP_PATH_PARTIAL):
                    continue

                folder_count += 1

                for filename in filenames:
                    file_ext = os.path.splitext(filename)[1].lower()
                    filepath = os.path.join(dirpath, filename)
                    relative_path = os.path.relpath(filepath, target_dir).replace('\\', '/')

                    # Catalog Images
                    if file_ext in IMAGE_EXTENSIONS:
                        found_images.append(relative_path)
                        image_count += 1
                        file_type_counts[file_ext] += 1
                        continue

                    # Process Text Files
                    if file_ext in INCLUDE_EXTENSIONS:
                        
                        # Apply smart filters (Size limit, Minified files)
                        is_allowed, reason = is_file_allowed(filepath, filename)
                        if not is_allowed:
                            print(f"{Colors.WARNING}[⏭️  SKIP] {relative_path} -> {reason}{Colors.ENDC}")
                            continue

                        try:
                            # Record modification time for summary
                            mod_time_utc = datetime.datetime.utcfromtimestamp(os.path.getmtime(filepath))
                            mod_time_ist = mod_time_utc + datetime.timedelta(hours=5, minutes=30)
                            recent_modifications.append((mod_time_ist, relative_path))

                            # Read content
                            with open(filepath, 'r', encoding='utf-8') as code_f:
                                content = code_f.read()

                            if filename.lower().endswith('.php'):
                                content = content.lstrip()

                            # Write directly to output file
                            out_f.write(f"// ==========================================\n")
                            out_f.write(f"// FILE: {relative_path}\n")
                            out_f.write(f"// LAST MODIFIED: {mod_time_ist.strftime('%Y-%m-%d %H:%M:%S')}\n")
                            out_f.write(f"// ==========================================\n\n")
                            out_f.write(content.rstrip('\n') + "\n\n")
                            
                            file_count += 1
                            file_type_counts[file_ext] += 1
                            
                            print(f"{Colors.OKGREEN}[✅ READ] {relative_path}{Colors.ENDC}")

                        except Exception as e:
                            print(f"{Colors.FAIL}[❌ ERROR] {relative_path} -> {e}{Colors.ENDC}")
                            out_f.write(f"// ERROR READING FILE: {relative_path} -> {e}\n\n")

            # --- 4. Append Appendices (Summaries) ---
            # Writing summaries at the end of the file is highly efficient
            out_f.write("\n\n==============================================================\n")
            out_f.write("📌 APPENDIX A: RECENTLY MODIFIED FILES\n")
            out_f.write("==============================================================\n")
            recent_modifications.sort(reverse=True)
            for mod_time, path in recent_modifications[:RECENT_FILES_LIMIT]:
                out_f.write(f" - {path} ({mod_time.strftime('%Y-%m-%d %H:%M:%S')})\n")

            out_f.write("\n\n==============================================================\n")
            out_f.write("🖼️ APPENDIX B: IMAGE ASSETS CATALOG\n")
            out_f.write("==============================================================\n")
            if found_images:
                for img in sorted(found_images):
                    out_f.write(f" - {img}\n")
            else:
                out_f.write(" - No images found in the target directory.\n")

            out_f.write("\n\n==============================================================\n")
            out_f.write("📊 APPENDIX C: FINAL METRICS\n")
            out_f.write("==============================================================\n")
            out_f.write(f" Total Folders Scanned : {folder_count}\n")
            out_f.write(f" Total Text Files Read : {file_count}\n")
            out_f.write(f" Total Images Detected : {image_count}\n")
            out_f.write(f" File Type Breakdown   :\n")
            for ext, count in sorted(file_type_counts.items()):
                out_f.write(f"    • {ext} : {count} files\n")
            
            end_time = get_ist_now()
            duration = (end_time - start_time).total_seconds()
            out_f.write(f"\n Process Completed in : {duration:.2f} seconds\n")
            out_f.write(f"==============================================================\n")

    except Exception as e:
        print(f"{Colors.FAIL}\n❌ Fatal Error during file writing: {e}{Colors.ENDC}")
        sys.exit(1)

    # --- 5. Final Console Output ---
    print(f"\n{Colors.OKCYAN}{Colors.BOLD}🎉 MERGE COMPLETE!{Colors.ENDC}")
    print(f"🗂️  Folders Scanned : {folder_count}")
    print(f"📄 Files Merged    : {file_count}")
    print(f"⏱️  Time Taken      : {duration:.2f} seconds")
    print(f"{Colors.OKGREEN}✅ Report securely saved at: {os.path.abspath(output_file)}{Colors.ENDC}\n")

if __name__ == '__main__':
    try:
        generate_report()
    except KeyboardInterrupt:
        print(f"\n{Colors.FAIL}⚠️ Process interrupted by user. Exiting gracefully...{Colors.ENDC}")
        sys.exit(0)