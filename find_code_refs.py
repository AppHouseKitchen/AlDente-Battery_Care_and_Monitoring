#!/usr/bin/env python3
"""Find code that references Paddle activation strings."""

import struct

BINARY = "/tmp/AlDente_arm64"

def find_string(binary, target):
    with open(binary, 'rb') as f:
        data = f.read()
    return data.find(target.encode())

def scan_for_refs(binary, target_addr):
    """Scan for adrp+add patterns that reference target_addr."""
    with open(binary, 'rb') as f:
        data = f.read()
    
    page = target_addr & ~0xFFF
    offset = target_addr & 0xFFF
    
    refs = []
    for i in range(0, len(data) - 8, 4):
        instr = struct.unpack('<I', data[i:i+4])[0]
        if (instr & 0x9f000000) == 0x90000000:  # adrp
            imm = ((instr >> 5) & 0x7ffff)
            if imm & 0x40000:
                imm |= 0xfffff80000
            target_page = (i & ~0xfff) + (imm << 12)
            
            if target_page == page:
                # Check next instruction
                next_instr = struct.unpack('<I', data[i+4:i+8])[0]
                if (next_instr & 0xff000000) == 0x91000000:  # add reg, reg, imm12
                    imm12 = (next_instr >> 10) & 0xfff
                    if imm12 * 4 == offset:
                        refs.append(i)
    
    return refs

strings_to_find = [
    "PADDLE ACTIVATION STATE: verified",
    "because pro version is not enabled"
]

for s in strings_to_find:
    addr = find_string(BINARY, s)
    if addr != -1:
        print(f"String '{s}' at {hex(addr)}")
        refs = scan_for_refs(BINARY, addr)
        if refs:
            print(f"  Found {len(refs)} code references: {[hex(r) for r in refs]}")
        else:
            print(f"  No code references found")
    else:
        print(f"String '{s}' not found")