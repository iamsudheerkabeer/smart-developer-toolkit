import os
import re

# ==============================================================================
# 🚀 SMART RESTORE TOOL (For v2.0 Merge Reports)
# ==============================================================================
# Developer : Sudheer Kabeer
# Website   : https://www.sudheer.xyz
# Contact   : +91 9020645214
# Purpose   : Extracts and restores original project files from the 
#             Smart Merge Tool reports precisely.
# ==============================================================================

MERGED_FOLDER = "merged_reports"
RESTORE_BASE_FOLDER = "restores"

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
    os.system('cls' if os.name == 'nt' else 'clear')
    print(f"{Colors.OKCYAN}{Colors.BOLD}")
    print("======================================================")
    print("           🔄 SMART PROJECT RESTORE TOOL            ")
    print("======================================================")
    print(f" Developer : Sudheer Kabeer")
    print(f" Website   : https://www.sudheer.xyz")
    print(f" Contact   : +91 9020645214")
    print(f"======================================================{Colors.ENDC}\n")

def list_merged_files():
    if not os.path.exists(MERGED_FOLDER):
        print(f"{Colors.FAIL}❌ Folder not found: {MERGED_FOLDER}{Colors.ENDC}")
        return []

    files = [f for f in os.listdir(MERGED_FOLDER) if f.endswith('.txt') and os.path.isfile(os.path.join(MERGED_FOLDER, f))]

    if not files:
        print(f"{Colors.WARNING}⚠️ No merged TXT files found in '{MERGED_FOLDER}'.{Colors.ENDC}")
        return []

    print(f"{Colors.BOLD}📄 Available Merged Reports:{Colors.ENDC}\n")
    for idx, fname in enumerate(files, 1):
        print(f" {Colors.OKBLUE}{idx}.{Colors.ENDC} {fname}")

    return files

def choose_file(files):
    while True:
        choice = input(f"\n{Colors.WARNING}🔢 Enter file number to restore (or 'Q' to quit): {Colors.ENDC}").strip()
        if choice.upper() == 'Q':
            exit()
        
        if choice.isdigit():
            choice_num = int(choice)
            if 1 <= choice_num <= len(files):
                return files[choice_num - 1]

        print(f"{Colors.FAIL}❌ Invalid selection. Please enter a valid number.{Colors.ENDC}")

def create_restore_folder(file_name):
    os.makedirs(RESTORE_BASE_FOLDER, exist_ok=True)
    base_name = os.path.splitext(file_name)[0]
    safe_name = re.sub(r'[\\/:*?"<>|]', '_', base_name)
    restore_folder = os.path.join(RESTORE_BASE_FOLDER, safe_name)

    original_folder = restore_folder
    counter = 1
    while os.path.exists(restore_folder):
        restore_folder = f"{original_folder}_v{counter}"
        counter += 1

    os.makedirs(restore_folder)
    return restore_folder

def clean_and_save_file(base_dir, relative_path, content_lines):
    """Cleans up decorative borders before saving."""
    if not relative_path:
        return False
        
    # Remove trailing empty lines and decorative borders left by the merge tool
    while content_lines and (
        content_lines[-1].strip() == '' or 
        content_lines[-1].strip() == '// ==========================================' or
        content_lines[-1].strip().startswith('==============================')
    ):
        content_lines.pop()

    output_path = os.path.join(base_dir, relative_path)
    output_folder = os.path.dirname(output_path)

    if output_folder:
        os.makedirs(output_folder, exist_ok=True)

    try:
        with open(output_path, 'w', encoding='utf-8') as out_file:
            out_file.writelines(content_lines)
        print(f"{Colors.OKGREEN}[✔️ RESTORED]{Colors.ENDC} {relative_path}")
        return True
    except Exception as e:
        print(f"{Colors.FAIL}[❌ ERROR]{Colors.ENDC} Writing {relative_path}: {e}")
        return False

def restore_files_from_merged(merged_file_path, restore_folder):
    print(f"\n{Colors.OKCYAN}🔁 Analyzing Report : {merged_file_path}{Colors.ENDC}")
    print(f"{Colors.OKCYAN}📦 Output Directory : {restore_folder}{Colors.ENDC}\n")

    with open(merged_file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    current_file = None
    current_content = []
    parsing_content = False
    restored_count = 0

    for line in lines:
        line_strip = line.strip()

        # 🛑 Stop parsing completely if we hit the Appendix section
        if line_strip.startswith('📌 APPENDIX A:'):
            break

        # 🟢 Detect the start of a new file
        if line_strip.startswith('// FILE: '):
            # Save the PREVIOUS file before starting the new one
            if current_file:
                if clean_and_save_file(restore_folder, current_file, current_content):
                    restored_count += 1

            # Setup for the NEW file
            current_file = line_strip.split('// FILE: ')[1].strip()
            current_content = []
            parsing_content = False  # We are in the header block
            continue

        # 🟡 Handle the content inside the file
        if current_file:
            if not parsing_content:
                # Skip the "LAST MODIFIED" line
                if line_strip.startswith('// LAST MODIFIED:'):
                    continue
                # Once we hit the bottom border of the header, the actual code begins
                if line_strip == '// ==========================================':
                    parsing_content = True
                    continue
            else:
                # Append actual source code
                current_content.append(line)

    # 💾 Save the very last file in the loop
    if current_file and current_content:
        if clean_and_save_file(restore_folder, current_file, current_content):
            restored_count += 1

    print(f"\n{Colors.BOLD}{Colors.OKGREEN}✅ Restore Process Completed Successfully!{Colors.ENDC}")
    print(f"📄 Total Files Restored : {restored_count}")
    print(f"📁 Output Location      : {os.path.abspath(restore_folder)}")

# ========================================================
# MAIN EXECUTION
# ========================================================
if __name__ == '__main__':
    try:
        print_banner()
        files = list_merged_files()

        if not files:
            exit()

        selected_file = choose_file(files)
        merged_file_path = os.path.join(MERGED_FOLDER, selected_file)
        
        restore_folder = create_restore_folder(selected_file)
        restore_files_from_merged(merged_file_path, restore_folder)
        
    except KeyboardInterrupt:
        print(f"\n{Colors.FAIL}⚠️ Process interrupted by user. Exiting gracefully...{Colors.ENDC}")
        