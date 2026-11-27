#!/usr/bin/env python3
"""Find the function start and analyze the license check control flow."""

import capstone
import struct

BINARY = "/tmp/AlDente_arm64"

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
            # Function prologue: sub sp, x29, #N
            if (instr & 0xff000000) == 0xd1000000:
                return offset
            # Or stp x29, x30, [sp, #N]!
            if (instr & 0xff0003f0) == 0xfd0003b0:
                return offset
    return target_addr

def main():
    print("Finding function start for license check code...")
    
    # The license check code is around offset 0x1a0a1c
    target = 0x1a0a1c
    
    # Find function start
    func_start = find_function_start(BINARY, target)
    print(f"Function start: {hex(func_start)}")
    
    # Disassemble from function start
    print(f"\nDisassembling from {hex(func_start)}:")
    print("-" * 60)
    
    instructions = disassemble_range(BINARY, func_start, 800)
    
    # Look for the branch that leads to the "pro version not enabled" code
    for i, insn in enumerate(instructions):
        print(f"{hex(insn.address)}: {insn.mnemonic} {insn.op_str}")
        
        # Stop when we reach the prologue of the next function
        if insn.mnemonic == 'sub' and 'sp' in insn.op_str:
            if i > 10:  # Not the first instruction
                break
        
        if i > 100:
            break

if __name__ == '__main__':
    main()