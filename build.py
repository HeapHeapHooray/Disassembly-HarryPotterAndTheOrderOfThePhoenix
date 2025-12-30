#!/usr/bin/env python3
"""
Build script for HP.EXE reassembly.
Assembles all sections and rebuilds the complete PE executable.
"""
import subprocess
import sys
import os
import hashlib

def run_command(cmd, description):
    """Run a shell command and handle errors."""
    print(f"\n{description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"ERROR: {description} failed!")
        if e.stderr:
            print(e.stderr)
        return False

def assemble_sections():
    """Assemble all ASM files to binary sections."""
    print("=" * 60)
    print("STEP 1: ASSEMBLING SECTIONS")
    print("=" * 60)

    # Create intermediate directory
    os.makedirs('intermediate', exist_ok=True)

    sections = [
        ("hp_text_perfect.asm", "intermediate/hp_text_new.bin", ".text section"),
        ("hp_hatred_perfect.asm", "intermediate/hp_hatred_new.bin", "HATRED section"),
        ("hp_rdata_perfect.asm", "intermediate/hp_rdata_new.bin", ".rdata section"),
        ("hp_data_perfect.asm", "intermediate/hp_data_new.bin", ".data section"),
    ]

    for asm_file, bin_file, description in sections:
        if not os.path.exists(asm_file):
            print(f"ERROR: {asm_file} not found!")
            return False

        cmd = f"yasm -f bin {asm_file} -o {bin_file}"
        if not run_command(cmd, f"Assembling {description}"):
            return False

        # Check output size
        size = os.path.getsize(bin_file)
        print(f"  ✓ Created {bin_file} ({size:,} bytes)")

    return True

def rebuild_executable():
    """Rebuild the complete PE executable."""
    print("\n" + "=" * 60)
    print("STEP 2: REBUILDING EXECUTABLE")
    print("=" * 60)

    # Import the rebuild function
    try:
        from rebuild_pe import rebuild_pe_executable, verify_rebuild

        rebuilt_file = rebuild_pe_executable()
        verify_rebuild(rebuilt_file)

        return True
    except Exception as e:
        print(f"ERROR: Rebuild failed - {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main build process."""
    print("HP.EXE Build Script")
    print("=" * 60)

    # Check for required files
    required_files = [
        "hp_text_perfect.asm",
        "hp_hatred_perfect.asm",
        "hp_rdata_perfect.asm",
        "hp_data_perfect.asm",
        "pe_headers/hp_headers.bin",
        "pe_headers/hp_rsrc.bin",
        "rebuild_pe.py"
    ]

    missing = [f for f in required_files if not os.path.exists(f)]
    if missing:
        print("ERROR: Missing required files:")
        for f in missing:
            print(f"  - {f}")
        return 1

    # Step 1: Assemble sections
    if not assemble_sections():
        print("\n" + "=" * 60)
        print("BUILD FAILED: Assembly error")
        print("=" * 60)
        return 1

    # Step 2: Rebuild executable
    if not rebuild_executable():
        print("\n" + "=" * 60)
        print("BUILD FAILED: Rebuild error")
        print("=" * 60)
        return 1

    print("\n" + "=" * 60)
    print("BUILD SUCCESSFUL!")
    print("=" * 60)
    print("\nOutput: bin/hp_rebuilt.exe")

    return 0

if __name__ == '__main__':
    sys.exit(main())
