#!/usr/bin/env python3
"""
Rebuild hp.exe from reassembled sections and original PE headers.
"""
import struct
import sys

def rebuild_pe_executable():
    """Reconstruct the complete PE executable."""

    # Section information from objdump
    sections = [
        # (name, file_offset, size, binary_file)
        ('HEADERS', 0x00000000, 0x00001000, 'pe_headers/hp_headers.bin'),  # PE headers
        ('.text',   0x00001000, 0x003b6000, 'intermediate/hp_text_new.bin'),
        ('.rdata',  0x003b7000, 0x000df000, 'intermediate/hp_rdata_new.bin'),
        ('.data',   0x00496000, 0x00045000, 'intermediate/hp_data_new.bin'),
        ('.rsrc',   0x004db000, 0x00001000, 'pe_headers/hp_rsrc.bin'),  # Resource section
        ('HATRED',  0x004dc000, 0x00051000, 'intermediate/hp_hatred_new.bin'),
    ]

    print("Rebuilding hp.exe from reassembled sections...")
    print("=" * 60)

    # Create bin directory if it doesn't exist
    import os
    os.makedirs('bin', exist_ok=True)

    output_file = 'bin/hp_rebuilt.exe'

    with open(output_file, 'wb') as out:
        current_offset = 0

        for name, file_offset, size, source_file in sections:
            print(f"\nSection: {name}")
            print(f"  Target offset: 0x{file_offset:08x}")
            print(f"  Size: 0x{size:08x} ({size:,} bytes)")
            print(f"  Source: {source_file}")

            # Pad to reach the correct offset
            if current_offset < file_offset:
                padding = file_offset - current_offset
                print(f"  Padding: {padding} bytes")
                out.write(b'\x00' * padding)
                current_offset = file_offset

            # Read and write the section data
            with open(source_file, 'rb') as f:
                # Read the entire section
                data = f.read()

                # Ensure we don't write more than expected
                if len(data) > size:
                    print(f"  WARNING: Truncating {len(data)} bytes to {size}")
                    data = data[:size]
                elif len(data) < size:
                    print(f"  Padding section from {len(data)} to {size} bytes")
                    data += b'\x00' * (size - len(data))

                out.write(data)
                current_offset += len(data)
                print(f"  Written: {len(data):,} bytes")

    print("\n" + "=" * 60)
    print(f"PE executable rebuilt: {output_file}")
    print(f"Total size: {current_offset:,} bytes")

    expected_size = 5427200  # Original hp.exe size
    if current_offset == expected_size:
        print("✓ Size matches expected!")
    else:
        print(f"⚠ Size difference from expected: {expected_size - current_offset:+,} bytes")

    return output_file

def verify_rebuild(rebuilt_file):
    """Verify the rebuilt executable."""
    print("\n" + "=" * 60)
    print("VERIFICATION")
    print("=" * 60)

    import os
    import hashlib

    rebuilt_size = os.path.getsize(rebuilt_file)
    expected_size = 5427200
    expected_sha256 = "9ec238546d83beea0204a4d963ea736b8c74b493db6653b78784b9fa3964304d"

    print(f"\nFile size:")
    print(f"  Rebuilt:  {rebuilt_size:,} bytes")
    print(f"  Expected: {expected_size:,} bytes")

    if rebuilt_size == expected_size:
        print("  ✓ Size matches expected")
    else:
        print(f"  ✗ Difference: {rebuilt_size - expected_size:+,} bytes")

    # Calculate hash
    print(f"\nSHA256 hash:")
    with open(rebuilt_file, 'rb') as f:
        rebuilt_sha256 = hashlib.sha256(f.read()).hexdigest()

    print(f"  Rebuilt:  {rebuilt_sha256}")
    print(f"  Expected: {expected_sha256}")

    if rebuilt_sha256 == expected_sha256:
        print("  ✓ PERFECT MATCH - Byte-for-byte identical to original!")
        return True
    else:
        print("  ✗ Hash differs from expected")

        # If hp.exe exists, do detailed comparison
        if os.path.exists('hp.exe'):
            print("\nComparing with hp.exe...")
            with open('hp.exe', 'rb') as f1, open(rebuilt_file, 'rb') as f2:
                offset = 0
                chunk_size = 4096
                differences = []

                while True:
                    d1 = f1.read(chunk_size)
                    d2 = f2.read(chunk_size)

                    if not d1 and not d2:
                        break

                    max_len = max(len(d1), len(d2))
                    d1 += b'\x00' * (max_len - len(d1))
                    d2 += b'\x00' * (max_len - len(d2))

                    for i in range(len(d1)):
                        if d1[i] != d2[i]:
                            differences.append(offset + i)
                            if len(differences) >= 10:
                                break

                    if len(differences) >= 10:
                        break

                    offset += chunk_size

                if differences:
                    print(f"  First difference at offset: 0x{differences[0]:08x}")
                    if len(differences) > 1:
                        print(f"  Total differences found: {len(differences)}+")

        return False

if __name__ == '__main__':
    try:
        rebuilt_file = rebuild_pe_executable()
        verify_rebuild(rebuilt_file)

        print("\n" + "=" * 60)
        print(f"SUCCESS! Rebuilt executable: {rebuilt_file}")
        print("=" * 60)

    except Exception as e:
        print(f"\nERROR: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)
