#!/bin/bash
# Only set BST5=1 and MOTG=0 if not already set, NEVER cut power!
# Set AXP288 registers to clean host mode
i2cset -f -y 4 0x34 0x30 0xa2 2>/dev/null || true
i2cset -f -y 4 0x34 0x2c 0x00 2>/dev/null || true
i2cset -f -y 4 0x34 0x2d 0x00 2>/dev/null || true

# If extcon_axp288 or max17042_battery loaded, remove them
modprobe -r extcon_axp288 axp288_charger max17042_battery 2>/dev/null || true
