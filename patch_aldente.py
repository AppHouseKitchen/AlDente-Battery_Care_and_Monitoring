#!/usr/bin/env python3
"""Patch AlDente binary to always show as pro version."""

import shutil
import struct

BINARY_ORIG = "/tmp/AlDente_arm64_current"
BINARY_PATCHED = "/tmp/AlDente_arm64_patched"

# The license check is at 0x1a09b0: b.ne #0x1a1fb4
# Original logic:
#   ldrb w8, [x23, #0x28]    ; Load license status
#   cmp w8, #1               ; Compare to 1 (enabled)
#   b.ne #0x1a1fb4           ; If not enabled, branch to "not enabled" code
#
# To always enable pro, we replace the branch with a NOP.
# ARM64 NOP instruction: d503201f (little-endian: 1f 20 03 d5)

LICENSE_CHECK_OFFSET = 0x1a09b0

def main():
    print("Patching AlDente binary...")
    print("=" * 60)
    
    # Copy original to patched
    shutil.copy(BINARY_ORIG, BINARY_PATCHED)
    
    # Read the original bytes
    with open(BINARY_PATCHED, 'r+b') as f:
        f.seek(LICENSE_CHECK_OFFSET)
        original_bytes = f.read(4)
        original = struct.unpack('<I', original_bytes)[0]
        print(f"Original instruction: {original_bytes.hex()} (0x{original:08X})")
        
        # Replace with NOP
        nop = 0xd503201f
        nop_bytes = struct.pack('<I', nop)
        print(f"NOP instruction:      {nop_bytes.hex()} (0x{nop:08X})")
        
        f.seek(LICENSE_CHECK_OFFSET)
        f.write(nop_bytes)
    
    print(f"\nPatched binary saved to: {BINARY_PATCHED}")
    print("\nVerifying patch...")
    
    # Verify
    with open(BINARY_PATCHED, 'rb') as f:
        f.seek(LICENSE_CHECK_OFFSET)
        verify = f.read(4)
        verify_val = struct.unpack('<I', verify)[0]
        if verify_val == nop:
            print("✓ Patch verified: NOP instruction in place")
        else:
            print("✗ Patch verification failed")

if __name__ == '__main__':
    main()