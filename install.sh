#!/bin/bash
# ==============================================================================
# Medion Lifetab P8912 (MD 99066 / MD 99631) Full Automated Linux Installer
# ==============================================================================

set -e

if [ "$EUID" -ne 0 ]; then
    echo "[-] Please run this script as root (sudo ./install.sh)"
    exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "[*] Installing Medion Lifetab P8912 configurations from: $SCRIPT_DIR"

# 1. Install prerequisites
echo "[+] Installing required software packages..."
apt update || true
apt install -y \
    build-essential \
    linux-headers-$(uname -r) \
    iio-sensor-proxy \
    xdotool \
    python3-evdev \
    onboard \
    network-manager \
    bluez \
    blueman \
    alsa-utils \
    pulseaudio \
    pulseaudio-utils \
    x11-xserver-utils \
    x11-utils

# 2. Touchscreen Driver, Calibration & Autorotation
echo "[+] Configuring Touchscreen Driver, Calibration, and Autorotation..."
if [ -d "$SCRIPT_DIR/touchscreen/kernel_driver" ]; then
    echo "[+] Building and installing patched Goodix GT9271 kernel module..."
    cd "$SCRIPT_DIR/touchscreen/kernel_driver"
    make clean || true
    make
    mkdir -p "/lib/modules/$(uname -r)/updates"
    cp goodix_ts.ko "/lib/modules/$(uname -r)/updates/goodix_ts.ko"
    depmod -a
    modprobe -r goodix goodix_ts 2>/dev/null || true
    modprobe goodix_ts || true
    cd "$SCRIPT_DIR"
fi

mkdir -p /etc/X11/xorg.conf.d
cp "$SCRIPT_DIR/touchscreen/99-goodix-touch.conf" /etc/X11/xorg.conf.d/99-goodix-touch.conf
cp "$SCRIPT_DIR/touchscreen/medion-autorotate.sh" /usr/local/bin/medion-autorotate.sh
chmod +x /usr/local/bin/medion-autorotate.sh
cp "$SCRIPT_DIR/touchscreen/medion-autorotate.service" /etc/systemd/system/medion-autorotate.service

# 3. Touch Gestures Daemon (Long-press right click & 2-finger tap)
echo "[+] Installing Touch Gestures Daemon..."
cp "$SCRIPT_DIR/gestures/touch-gestures-daemon.py" /usr/local/bin/touch-gestures-daemon.py
chmod +x /usr/local/bin/touch-gestures-daemon.py
cp "$SCRIPT_DIR/gestures/touch-gestures.service" /etc/systemd/system/touch-gestures.service

# 4. Audio Routing & Codec Quirks (Realtek RT5640)
echo "[+] Configuring Audio Routing and RT5640 Codec Quirks..."
cp "$SCRIPT_DIR/audio/snd_soc_sst_bytcr_rt5640.conf" /etc/modprobe.d/snd_soc_sst_bytcr_rt5640.conf
mkdir -p /usr/share/alsa/ucm2/Intel/bytcr-rt5640
cp "$SCRIPT_DIR/audio/HiFi.conf" /usr/share/alsa/ucm2/Intel/bytcr-rt5640/HiFi.conf
cp "$SCRIPT_DIR/audio/fix_sound.sh" /root/fix_sound.sh
chmod +x /root/fix_sound.sh
cp "$SCRIPT_DIR/audio/medion-sound-init.service" /etc/systemd/system/medion-sound-init.service

# 5. Display Backlight & DPMS Sleep Management
echo "[+] Configuring Display Backlight and DPMS Sleep Manager..."
mkdir -p /etc/initramfs-tools
grep -q 'pwm-lpss' /etc/initramfs-tools/modules 2>/dev/null || echo 'pwm-lpss' >> /etc/initramfs-tools/modules
grep -q 'pwm-lpss-platform' /etc/initramfs-tools/modules 2>/dev/null || echo 'pwm-lpss-platform' >> /etc/initramfs-tools/modules
cp "$SCRIPT_DIR/display/medion-backlight-dpms.py" /usr/local/bin/medion-backlight-dpms.py
chmod +x /usr/local/bin/medion-backlight-dpms.py
cp "$SCRIPT_DIR/display/medion-backlight-dpms.service" /etc/systemd/system/medion-backlight-dpms.service

# 6. Network (Wi-Fi & Bluetooth)
echo "[+] Configuring Wi-Fi & Bluetooth Stability..."
mkdir -p /etc/NetworkManager/conf.d
cp "$SCRIPT_DIR/network/disable-wifi-powersave.conf" /etc/NetworkManager/conf.d/disable-wifi-powersave.conf
cp "$SCRIPT_DIR/network/NetworkManager.conf" /etc/NetworkManager/NetworkManager.conf
cp "$SCRIPT_DIR/network/interfaces" /etc/network/interfaces
cp "$SCRIPT_DIR/network/medion-wifi-selector.py" /usr/local/bin/medion-wifi-selector.py
chmod +x /usr/local/bin/medion-wifi-selector.py
mkdir -p /usr/share/applications
cp "$SCRIPT_DIR/network/medion-wifi-selector.desktop" /usr/share/applications/medion-wifi-selector.desktop || true

# 7. System & GRUB
echo "[+] Updating GRUB configuration..."
if [ -f /etc/default/grub ]; then
    python3 -c "
path = '/etc/default/grub'
txt = open(path).read()
changed = False
if 'snd_soc_sst_bytcr_rt5640.quirk' not in txt:
    txt = txt.replace('GRUB_CMDLINE_LINUX=\"\"', 'GRUB_CMDLINE_LINUX=\"snd_soc_sst_bytcr_rt5640.quirk=0x40543423\"')
    changed = True
if 'intel_idle.max_cstate=1' not in txt and 'GRUB_CMDLINE_LINUX_DEFAULT' in txt:
    txt = txt.replace('quiet', 'quiet intel_idle.max_cstate=1')
    changed = True
if changed:
    open(path, 'w').write(txt)
"
fi

# 8. Reload and Enable Services
echo "[+] Enabling systemd services..."
systemctl daemon-reload
systemctl enable medion-autorotate.service
systemctl enable touch-gestures.service
systemctl enable medion-sound-init.service
systemctl enable medion-backlight-dpms.service
systemctl enable NetworkManager

# 9. Update initramfs & GRUB
echo "[+] Rebuilding initramfs (including PWM drivers)..."
update-initramfs -u

echo "[+] Rebuilding GRUB boot config..."
update-grub

# 10. Apply Touch UI Settings
if [ -f "$SCRIPT_DIR/ui/apply_touch_ui.sh" ]; then
    echo "[+] Applying Touch-Friendly UI tweaks..."
    bash "$SCRIPT_DIR/ui/apply_touch_ui.sh" || true
fi

echo ""
echo "=============================================================================="
echo " [✓] Medion Lifetab P8912 installation completed successfully!"
echo "     Please reboot the tablet now to apply all kernel and hardware changes:"
echo "     sudo reboot"
echo "=============================================================================="
