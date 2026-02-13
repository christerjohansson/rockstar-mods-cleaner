import os
import shutil
import sys
import ctypes


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


# Hardcoded list of files to keep (originally from index.md)
FILES_TO_KEEP = [
    # Base Game Files
    'Installers', 'update', 'x64', '_CommonRedist', 'BattlEye',
    'bink2w64.dll', 'commandline.txt', 'common.rpf', 'd3dcompiler_46.dll',
    'd3dcsx_46.dll', 'fvad.dll', 'GFSDK_ShadowLib.win64.dll',
    'GFSDK_TXAA.win64.dll', 'GFSDK_TXAA_AlphaResolve.win64.dll',
    'GTA5.exe', 'GTA5_BE.exe', 'GTAVLanguageSelect.exe',
    'GTAVLauncher.exe', 'PlayGTAV.exe', 'libcurl.dll', 'libtox.dll',
    'opus.dll', 'opusenc.dll', 'title.rgl', 'toxmod.dll',
    'x64a.rpf', 'x64b.rpf', 'x64c.rpf', 'x64d.rpf', 'x64e.rpf',
    'x64f.rpf', 'x64g.rpf', 'x64h.rpf', 'x64i.rpf', 'x64j.rpf',
    'x64k.rpf', 'x64l.rpf', 'x64m.rpf', 'x64n.rpf', 'x64o.rpf',
    'x64p.rpf', 'x64q.rpf', 'x64r.rpf', 'x64s.rpf', 'x64t.rpf',
    'x64u.rpf', 'x64v.rpf', 'x64w.rpf', 'zlib1.dll',

    # Steam Install
    'steam_api64.dll', 'steam_appid.txt', 'installscript.vdf',
    'installscript_sdk.vdf', 'EntryPoints.txt',

    # Epic Games Install
    '.egstore', 'GPUPerfAPIDX11-x64.dll', 'NvPmApi.Core.win64.dll',
    'version.txt', 'ReadMe', 'Redistributables', 'EOSSDK-Win64-Shipping.dll',

    # GTA 5 Cleaner
    'gtavcleaner.exe', 'mods_disabled', 'index.md',

    # GTA 5 ENCHANCED
    'D3D12-REDIST', 'amd_ags_x64.dll', 'amd_fidelityfx_dx12.dll',
    'dstorage.dll', 'dstoragecore.dll', 'GFSDK_Aftermath_Lib.x64.dll',
    'GTA5_Enhanced.exe', 'GTA5_Enhanced_BE.exe', 'nvngx_dlss.dll',
    'oo2core_5_win64.dll', 'rpf.cache', 'sl.common.dll', 'sl.dlss.dll',
    'sl.interposer.dll', 'XCurl.dll'
]

def get_to_keep(root_dir):
    keep = []
    
    # Always keep the cleaner itself, the config, and the disabled folder
    # (Checking dynamically in case executable is renamed)
    if getattr(sys, 'frozen', False):
        exe_name = os.path.basename(sys.executable)
        keep.append(exe_name)
    else:
        script_name = os.path.basename(__file__)
        keep.append(script_name)

    # Add the hardcoded list
    keep.extend(FILES_TO_KEEP)
    
    final_keep = list(set(keep))
    print(f"Total files/folders to keep: {len(final_keep)}")
    return final_keep

def disable_mods(root_dir):
    items_in_root = os.listdir(root_dir)
    mods_disabled_dir = os.path.join(root_dir, "mods_disabled")
    os.makedirs(mods_disabled_dir, exist_ok=True)

    to_keep = get_to_keep(root_dir)
    
    if not to_keep:
        print("Error: Could not determine files to keep. Aborting to prevent deleting everything.")
        return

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
