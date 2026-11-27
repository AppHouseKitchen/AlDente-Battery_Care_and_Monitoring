#!/usr/bin/env python3
"""Find the license check by looking at code before the 'pro version' message."""

import capstone

BINARY = "/tmp/AlDente_arm64"

def disassemble_range(binary, start, size=400):
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    with open(binary, 'rb') as f:
        f.seek(start)
        code = f.read(size)
    return list(md.disasm(code, start))

def main():
    print("Looking for license check before 'pro version' message...")
    print("=" * 60)
    
    # The 'pro version' message code starts around 0x1a09f8
    # Let's look at the code before that to find the license check
    START = 0x1a0700
    END = 0x1a0a00
    
    instructions = disassemble_range(BINARY, START, END - START)
    
    print(f"Disassembling {hex(START)} to {hex(START + 300)}:")
    print("-" * 60)
    
    for i, insn in enumerate(instructions):
        print(f"{hex(insn.address)}: {insn.mnemonic} {insn.op_str}")
        
        # Stop when we reach the 'pro version' message code
        if insn.address >= 0x1a09f8:
            break

if __name__ == '__main__':
    main()