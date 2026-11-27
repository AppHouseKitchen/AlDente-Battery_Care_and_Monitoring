# Installations for AlDente Cracking

## Brew Formulae
- `capstone` - disassembly framework (5.0.9)

## Brew Casks
- `hopper-disassembler` - installation started but timed out (check if installed)

## Python Packages
- `capstone` - Python bindings for capstone (5.0.9) via pip3

## Downloaded Files
- `/tmp/AlDente.dmg` - AlDente v1.40.3 DMG file (12.1MB)

## Mounted Volumes
- `/Volumes/AlDente` - mounted from AlDente.dmg

## Cleanup Commands
```bash
# Unmount DMG
hdiutil detach /Volumes/AlDente

# Remove DMG file
rm /tmp/AlDente.dmg

# Remove brew installations
brew uninstall capstone
brew uninstall --cask hopper-disassembler  # if installed

# Remove Python package
pip3 uninstall capstone
```
