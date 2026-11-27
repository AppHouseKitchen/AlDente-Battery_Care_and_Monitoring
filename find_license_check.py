#!/usr/bin/env python3
"""Find license check function in AlDente arm64 binary."""

import capstone
import struct
import subprocess

BINARY = "/tmp/AlDente_arm64"
TARGET_STRING = b"because pro version is not enabled"

def find_string_address(binary, target):
    """Find the address of a string in the binary."""
    with open(binary, 'rb') as f:
        data = f.read()
    
    idx = data.find(target)
    if idx == -1:
        return None
    return idx

def find_references(binary, string_addr):
    """Find code that references the string address (adrp + add pattern)."""
    with open(binary, 'rb') as f:
        data = f.read()
    
    # ARM64 adrp instruction: b0 xx xx xx (sets xN to page address)
    # Followed by add instruction: 91 xx xx xx (adds offset)
    # The string address is computed as: (adrp_page << 12) + (add_offset << 12)
    
    page_addr = string_addr & ~0xFFF  # 4KB page aligned
    offset = string_addr & 0xFFF
    
    refs = []
    # Search for adrp instructions that load the page
    adrp_pattern = struct.pack('<I', 0xb0000000)  # adrp opcode
    
    i = 0
    while i < len(data) - 4:
        instr = struct.unpack('<I', data[i:i+4])[0]
        if (instr & 0x9f000000) == 0x90000000:  # adrp
            # Decode page number (21 bits)
            imm_page = ((instr >> 5) & 0xFFFFF)
            # Sign extend
            if imm_page & 0x100000:
                imm_page = imm_page | 0xFFFFFE00000
            target_page = (i & ~0xFFF) + (imm_page << 12)
            
            if target_page == page_addr:
                # Found adrp that loads the page
                # Check next instruction for add with correct offset
                if i + 4 < len(data) - 4:
                    next_instr = struct.unpack('<I', data[i+4:i+8])[0]
                    if (next_instr & 0xff000000) == 0x91000000:  # add (register form)
                        # Check if it's add xN, xN, #imm12
                        if (next_instr & 0x00ffffff) == 0x00000000 or (next_instr >> 10) & 0xFFF == offset >> 12:
                            refs.append((i, i+4))
        i += 4
    
    return refs

def disassemble_function(binary, start, size=400):
    """Disassemble a function starting at start."""
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    md.detail = True
    
    with open(binary, 'rb') as f:
        f.seek(start)
        code = f.read(size)
    
    return list(md.disasm(code, start))

def main():
    print("Finding license check function in AlDente...")
    print("=" * 60)
    
    # Find string address
    str_addr = find_string_address(BINARY, TARGET_STRING)
    if str_addr is None:
        print("String not found!")
        return
    print(f"String found at offset: {hex(str_addr)}")
    
    # Find references
    refs = find_references(BINARY, str_addr)
    print(f"Found {len(refs)} references to the string")
    
    if not refs:
        print("No references found. Trying alternative approach...")
        # Try to find code that mentions the string via grep on disassembly
        return
    
    for ref in refs[:3]:
        adrp_addr, add_addr = ref
        print(f"\nReference at {hex(adrp_addr)} (adrp) / {hex(add_addr)} (add)")
        
        # Disassemble backwards to find function start
        func_start = find_function_start(BINARY, adrp_addr)
        print(f"Function start: {hex(func_start)}")
        
        # Disassemble the function
        try:
            instructions = disassemble_function(BINARY, func_start, 600)
            print(f"Disassembled {len(instructions)} instructions:")
            
            for insn in instructions[:30]:
                print(f"  {hex(insn.address)}: {insn.mnemonic} {insn.op_str}")
                
        except Exception as e:
            print(f"Error disassembling: {e}")

def find_function_start(binary, target_addr):
    """Scan backwards to find function prologue."""
    with open(binary, 'rb') as f:
        for offset in range(target_addr, 0, -4):
            f.seek(offset)
            data = f.read(4)
            if len(data) < 4:
                break
            instr = struct.unpack('<I', data)[0]
            # Function prologue: sub sp, x29, #N or stp x29, x30, [sp, #N]!
            if (instr & 0xff000000) == 0xd1000000:
                return offset
            if (instr & 0xff0003f0) == 0xfd0003b0:
                return offset
    return target_addr

if __name__ == '__main__':
    main()