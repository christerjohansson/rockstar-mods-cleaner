import os
import shutil
import sys
import ctypes


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def get_to_keep(root_dir):
    keep = []
    
    # Always keep the cleaner itself, the config, and the disabled folder
    keep.extend(["mods_disabled", "index.md"])
    if getattr(sys, 'frozen', False):
        keep.append(os.path.basename(sys.executable))
    else:
        keep.append(os.path.basename(__file__))

    # 1. Config file
    config_path = os.path.join(root_dir, 'index.md')
    if os.path.isfile(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # Skip empty lines, markdown headers, and comments
                if not line or line.startswith(('#', '/*', '//')):
                    continue
                # Remove markdown bullet point syntax if present
                if line.startswith(('- ', '* ', '+ ')):
                    line = line[2:].strip()
                # Remove quotes if present
                line = line.strip("'").strip('"')
                if line:
                    keep.append(line)
        return list(set(keep))

    # 2. Command-line argument
    if len(sys.argv) > 1:
        keep.extend(sys.argv[1:])
        return list(set(keep))

    # 3. Interactive input
    print("Enter comma-separated names of files/folders to keep:")
    user_input = input("To keep: ")
    additional_keep = [x.strip() for x in user_input.split(',') if x.strip()]
    keep.extend(additional_keep)
    return list(set(keep))

def disable_mods(root_dir):
    items_in_root = os.listdir(root_dir)
    mods_disabled_dir = os.path.join(root_dir, "mods_disabled")
    os.makedirs(mods_disabled_dir, exist_ok=True)

    to_keep = get_to_keep(root_dir)
    # Use lower-case set for case-insensitive matching on Windows
    to_keep_lower = {item.lower() for item in to_keep}

    for item in items_in_root:
        if item.lower() in to_keep_lower:
            continue
        
        src_path = os.path.join(root_dir, item)
        dest_path = os.path.join(mods_disabled_dir, item)
        try:
            shutil.move(src_path, dest_path)
            print(f"Moved {item} to mods_disabled")
        except Exception as e:
            print(f"Could not move {item}: {e}")

def enable_mods(root_dir):
    mods_disabled_dir = os.path.join(root_dir, "mods_disabled")
    if not os.path.isdir(mods_disabled_dir):
        print("No mods_disabled folder found. Nothing to restore.")
        return

    for item in os.listdir(mods_disabled_dir):
        src_path = os.path.join(mods_disabled_dir, item)
        dest_path = os.path.join(root_dir, item)
        try:
            shutil.move(src_path, dest_path)
            print(f"Restored {item} from mods_disabled")
        except Exception as e:
            print(f"Could not restore {item}: {e}")

def main():
    if os.name == 'nt' and not is_admin():
        print("This program must be run as an administrator.")
        input("Press Enter to exit...")
        sys.exit()

    # Use the folder where the EXE is located
    if getattr(sys, 'frozen', False):
        root_dir = os.path.dirname(sys.executable)
    else:
        root_dir = os.path.dirname(os.path.abspath(__file__))

    print("Choose an option:")
    print("1. Disable mods (move mods to mods_disabled)")
    print("2. Enable mods (restore mods from mods_disabled)")
    choice = input("Enter 1 or 2: ").strip()

    if choice == "1":
        disable_mods(root_dir)
    elif choice == "2":
        enable_mods(root_dir)
    else:
        print("Invalid choice. Exiting.")

    print("\n-----------------------------------------------------")
    print("Licensed under the MIT License. See LICENSE for details.")
    print("No Copyright (c) 2025")
    print("-----------------------------------------------------")
    input("Press Enter to exit...")


if __name__ == "__main__":
    main()
