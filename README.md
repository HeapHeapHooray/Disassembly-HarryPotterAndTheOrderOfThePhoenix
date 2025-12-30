# HP.EXE Reassembly

This folder contains everything needed to rebuild `hp.exe` from assembly source.

## Contents

- **Assembly Files** (4 sections):
  - `hp_text_perfect.asm` - Code section (65MB, 3.8MB assembled)
  - `hp_hatred_perfect.asm` - Custom code section (5.4MB, 322KB assembled)
  - `hp_rdata_perfect.asm` - Read-only data (5.6MB, 891KB assembled)
  - `hp_data_perfect.asm` - Initialized data (1.8MB, 276KB assembled)

- **Binary Components** (`pe_headers/`):
  - `hp_headers.bin` - PE headers (4KB)
  - `hp_rsrc.bin` - Resource section (4KB)

- **Build Scripts**:
  - `build.py` - Main build script (assembles + rebuilds PE)
  - `rebuild_pe.py` - PE reconstruction script

## Project Structure

```
Final/
├─ pe_headers/          # PE binary components
│  ├─ hp_headers.bin    # PE headers
│  └─ hp_rsrc.bin       # Resource section
├─ hp_*_perfect.asm     # Assembly source files (4 files)
├─ build.py             # Main build script
├─ rebuild_pe.py        # PE reconstruction script
├─ intermediate/        # Intermediate build files (created by build script)
│  └─ hp_*_new.bin      # Assembled section binaries
└─ bin/                 # Build output (created by build script)
   └─ hp_rebuilt.exe    # Final executable
```

## Requirements

- Python 3
- YASM assembler

Install YASM:
```bash
# Ubuntu/Debian
sudo apt install yasm

# macOS
brew install yasm

# Windows
# Download from http://yasm.tortall.net/
```

## Building

Simply run:
```bash
python3 build.py
```

This will:
1. Assemble all 4 ASM files to binary sections
2. Combine sections with PE headers and resources
3. Create `bin/hp_rebuilt.exe` (5.2MB)
4. Verify SHA256 hash matches original

## Output

**bin/hp_rebuilt.exe** - Byte-for-byte identical to original `hp.exe`
- Size: 5,427,200 bytes
- SHA256: `9ec238546d83beea0204a4d963ea736b8c74b493db6653b78784b9fa3964304d`

## PE Structure

```
hp_rebuilt.exe (PE32 for Intel 80386)
├─ PE Headers     @ 0x00000000 (4KB)
├─ .text section  @ 0x00001000 (3.8MB code)
├─ .rdata section @ 0x003b7000 (891KB read-only data)
├─ .data section  @ 0x00496000 (276KB data)
├─ .rsrc section  @ 0x004db000 (4KB resources)
└─ HATRED section @ 0x004dc000 (322KB code)
```

Entry Point: `0x006f5793`

## Manual Build

If you prefer to build manually:

```bash
# Step 1: Create intermediate directory
mkdir -p intermediate

# Step 2: Assemble sections
yasm -f bin hp_text_perfect.asm -o intermediate/hp_text_new.bin
yasm -f bin hp_hatred_perfect.asm -o intermediate/hp_hatred_new.bin
yasm -f bin hp_rdata_perfect.asm -o intermediate/hp_rdata_new.bin
yasm -f bin hp_data_perfect.asm -o intermediate/hp_data_new.bin

# Step 3: Rebuild PE
python3 rebuild_pe.py
```

## Notes

- Assembly files use `db` directives for byte-perfect reproduction
- No external dependencies on original executable
- Build is completely self-contained
- Verification is automatic via SHA256 hash
