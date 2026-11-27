#!/usr/bin/env python3
"""Analyze AlDente binary to find license check functions."""

import capstone
import struct
import sys

BINARY = "/Volumes/AlDente/AlDente.app/Contents/MacOS/AlDente"
ARCH = capstone.CS_ARCH_ARM64
MODE = capstone.CS_MODE_ARM

# From earlier objdump analysis, the "because pro version is not enabled" string
# is referenced from code around 0x1001a0a1c and 0x1001a0d28
TARGET_ADDRESSES = [0x1001a0a1c, 0x1001a0d28]

def find_function_start(binary, target_addr):
    """Scan backwards from target to find function start (prologue)."""
    with open(binary, 'rb') as f:
        f.seek(target_addr)
        for offset in range(target_addr, 0, -4):
            f.seek(offset)
            data = f.read(8)
            if len(data) < 8:
                break
            first = struct.unpack('<I', data[:4])[0]
            if (first & 0xff000000) == 0xd1000000:  # sub sp, x29, #N
                return offset
            if (first & 0xff0003f0) == 0xfd0003b0:  # stp x29, x30, [sp, #N]!
                return offset
    return target_addr

def analyze_function(binary, func_start, size=500):
    """Disassemble a function."""
    md = capstone.Cs(ARCH, MODE)
    md.detail = True
    
    with open(binary, 'rb') as f:
        f.seek(func_start)
        code = f.read(size)
    
    instructions = list(md.disasm(code, func_start))
    return instructions

def main():
    print("Analyzing AlDente binary for license check functions...")
    print("=" * 60)
    
    for target in TARGET_ADDRESSES:
        print(f"\nAnalyzing code around {hex(target)}:")
        print("-" * 40)
        
        func_start = find_function_start(BINARY, target)
        print(f"Function start: {hex(func_start)}")
        
        try:
            instructions = analyze_function(BINARY, func_start, 800)
            
            for i, insn in enumerate(instructions):
                if 'bl ' in insn.mnemonic or 'b ' in insn.mnemonic or 'adrp' in insn.mnemonic:
                    print(f"  {hex(insn.address)}: {insn.mnemonic} {insn.op_str}")
                
                if 'cmp' in insn.mnemonic or 'cbz' in insn.mnemonic or 'cbnz' in insn.mnemonic:
                    print(f"  {hex(insn.address)}: {insn.mnemonic} {insn.op_str}  <-- potential check")
                
                if i > 50:
                    break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == '__main__':
    main()