#!/usr/bin/env python3
"""Disassemble the code that shows 'because pro version is not enabled'."""

import capstone

BINARY = "/tmp/AlDente_arm64"

def disassemble_range(binary, start, size=400):
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    with open(binary, 'rb') as f:
        f.seek(start)
        code = f.read(size)
    return list(md.disasm(code, start))

def main():
    print("Disassembling code that references 'because pro version is not enabled'")
    print("=" * 60)
    
    # From earlier analysis, this code is at offset 0x1a0a1c in the original binary
    # In the extracted arm64 slice, this should be at a different offset
    # Let's find the string first and then locate nearby code
    
    with open(BINARY, 'rb') as f:
        data = f.read()
    
    str_offset = data.find(b"because pro version is not enabled")
    print(f"String found at offset: {hex(str_offset)}")
    
    # The code that loads this string would be before it in the binary
    # Let's disassemble the code section around the string
    # Actually, code and strings are in different sections
    
    # Let's try to find the function by looking at the objdump output format
    # The original objdump showed addresses like 0x1001a0a1c
    # In the extracted binary, the base is different
    
    # Let's try disassembling at offset 0x1a0a1c (the offset without the base)
    target = 0x1a0a1c
    print(f"Disassembling at offset {hex(target)}:")
    
    try:
        instructions = disassemble_range(BINARY, target - 100, 300)
        for insn in instructions:
            print(f"  {hex(insn.address)}: {insn.mnemonic} {insn.op_str}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    main()