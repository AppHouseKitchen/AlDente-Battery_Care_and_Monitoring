#!/usr/bin/env python3
"""Analyze AlDente binary - disassemble around license check strings."""

import capstone
import struct

BINARY = "/Volumes/AlDente/AlDente.app/Contents/MacOS/AlDente"
ARCH = capstone.CS_ARCH_ARM64
MODE = capstone.CS_MODE_ARM

def disassemble_range(binary, start, end):
    """Disassemble a range of addresses."""
    md = capstone.Cs(ARCH, MODE)
    md.detail = True
    
    with open(binary, 'rb') as f:
        f.seek(start)
        code = f.read(end - start)
    
    instructions = list(md.disasm(code, start))
    return instructions

def main():
    print("Disassembling around license check code...")
    print("=" * 60)
    
    # From objdump: code at 0x1001a0a1c references "because pro version is not enabled"
    # Let's disassemble 0x1001a0900 to 0x1001a0b00 (around that area)
    START = 0x1001a0900
    END = 0x1001a0b00
    
    print(f"Disassembling {hex(START)} to {hex(END)}:")
    print("-" * 40)
    
    try:
        instructions = disassemble_range(BINARY, START, END)
        
        for i, insn in enumerate(instructions):
            print(f"{hex(insn.address)}: {insn.mnemonic} {insn.op_str}")
            
            # Highlight potential license checks
            if 'bl ' in insn.mnemonic and ('license' in insn.op_str.lower() or 'pro' in insn.op_str.lower()):
                print(f"  ^^^ POTENTIAL LICENSE FUNCTION CALL")
            if 'b ' in insn.mnemonic and not 'bl' in insn.mnemonic:
                print(f"  ^^^ BRANCH")
                
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()