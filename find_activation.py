#!/usr/bin/env python3
"""Find and analyze Paddle activation state handling code."""

import capstone
import struct

BINARY = "/tmp/AlDente_arm64"
TARGET_STRING = b"PADDLE ACTIVATION STATE: verified"

def find_string_address(binary, target):
    with open(binary, 'rb') as f:
        data = f.read()
    idx = data.find(target)
    return idx

def disassemble_range(binary, start, size=400):
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    with open(binary, 'rb') as f:
        f.seek(start)
        code = f.read(size)
    return list(md.disasm(code, start))

def find_function_start(binary, target_addr):
    with open(binary, 'rb') as f:
        for offset in range(target_addr, 0, -4):
            f.seek(offset)
            data = f.read(4)
            if len(data) < 4:
                break
            instr = struct.unpack('<I', data)[0]
            if (instr & 0xff000000) == 0xd1000000:
                return offset
            if (instr & 0xff0003f0) == 0xfd0003b0:
                return offset
    return target_addr

def main():
    print("Finding Paddle activation code...")
    
    str_addr = find_string_address(BINARY, TARGET_STRING)
    if str_addr is None:
        print("String not found!")
        return
    
    print(f"String at offset: {hex(str_addr)}")
    
    # The string is likely loaded via adrp/add, then passed to a print function
    # Let's scan backwards from the string to find nearby code
    # Actually, let's just look at the binary around the string to understand its context
    
    with open(BINARY, 'rb') as f:
        f.seek(str_addr)
        data = f.read(100)
        print(f"Data around string: {data[:50]}")
    
    # Try to find code that references this string
    # In Swift, this would typically be a string literal in the __swift5_reflstr or __cstring section
    
    # Let's search for the string in the binary and then look for nearby code
    # that might be the activation state handling
    
    # Alternative: search for the Swift symbol that handles activation
    print("\nSearching for activation-related symbols...")
    import subprocess
    result = subprocess.run(['nm', BINARY], capture_output=True, text=True)
    for line in result.stdout.split('\n'):
        if 'activat' in line.lower() or 'paddle' in line.lower() or 'pro' in line.lower():
            if 'T ' in line or 't ' in line:  # text section (function)
                print(line)

if __name__ == '__main__':
    main()