# Medion Lifetab P8912 (MD 99066 / MD 99631) Linux Configuration

[![Linux](https://img.shields.io/badge/Linux-Kernel%206.x-blue.svg)](https://kernel.org)
[![Debian](https://img.shields.io/badge/Debian-12%20%2F%2013%20(Trixie)-red.svg)](https://debian.org)
[![Desktop](https://img.shields.io/badge/Desktop-XFCE4-orange.svg)](https://xfce.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Languages:** [English](README.md) | [Українська](README.uk.md)  
> **Installation Guide:** [Complete Guide: Stock Android to Debian Linux](INSTALL_FROM_ANDROID.md) | [Повний посібник українською](INSTALL_FROM_ANDROID.uk.md)

Complete configuration files, scripts, and systemd services to transform the **Medion Lifetab P8912** tablet into a fully working, stable, and touch-optimized personal computer running **Debian GNU/Linux** (tested on Debian 13 Trixie, Linux kernel 6.12+).

---

## 📱 Hardware Specifications

| Component | Model / Details |
|---|---|
| **Model** | Medion Lifetab P8912 (MD 99066 / MD 99631) |
| **Processor** | Intel Atom Z3735F (Bay Trail-CR), 4 cores @ 1.33–1.83 GHz (64-bit) |
| **BIOS / UEFI** | **Full 64-bit UEFI (x86_64)**, AMI Aptio CRB (`fw_platform_size = 64`) |
| **RAM** | 2 GB DDR3L-RS |
| **Internal Storage** | 32 GB eMMC 4.51 (SanDisk/Samsung), identified as `/dev/mmcblk1` |
| **Display** | 8.9" IPS FullHD 1920x1200 (16:10, 254 PPI), MIPI-DSI |
| **Touchscreen** | Goodix GT9271 (`GODX0911:01`), capacitive multi-touch |
| **Accelerometer** | Kionix KXTJ9 (`KIOX0009:00`), I2C sensor |
| **Audio Codec** | Realtek ALC5640 / RT5640 (`10EC5640:00`) + Intel SST Audio DSP |
| **Wi-Fi + Bluetooth** | Realtek RTL8723BS (SDIO Wi-Fi 802.11b/g/n + UART Bluetooth 4.0) |
| **Battery** | Li-Po ~6500 mAh |

---

## 🛠 Solved Hardware Issues & Features

### 1. Audio Fix (RT5640 Codec & Intel SST DSP)
* **Problem:** Complete silence from internal stereo speakers.
* **Root Cause:** The tablet's BIOS DMI table reports date `08/05/2015`, whereas the upstream Linux kernel quirk for Lifetab was pegged to `10/22/2015`. Consequently, the `snd_soc_sst_bytcr_rt5640` driver misrouted audio to `SSP0_AIF2` instead of the correct `SSP0_AIF1` port. Additionally, ALSA UCM lacked a functional `Speaker` profile.
* **Solution:**
  * Applied hardware quirk `snd_soc_sst_bytcr_rt5640.quirk=0x40543423` (`SSP0_AIF1 | SWAPPED_SPEAKERS | MCLK_EN | DIFF_MIC | IN3_MAP`).
  * Added stereo speaker profile configuration in `/usr/share/alsa/ucm2/Intel/bytcr-rt5640/HiFi.conf` (`Define.HaveSpeaker "2"`).
  * Unmuted ALSA mixer controls and Class-D amplifier via `/root/fix_sound.sh` and automated with `medion-sound-init.service`.

### 2. Display Backlight & DPMS Power Management
* **Problem:** During idle screen timeout, the display turned black, but the LED backlight remained powered on at 100% brightness, causing severe battery drain.
* **Root Cause:** The `i915` graphics driver loaded prior to the Intel LPSS PWM chip driver (`pwm-lpss-platform`), throwing `Failed to get the SoC PWM chip` and losing hardware control over the backlight PWM controller.
* **Solution:**
  * Added `pwm-lpss` and `pwm-lpss-platform` to `/etc/initramfs-tools/modules` and regenerated initramfs.
  * Created `medion-backlight-dpms.py` daemon and `medion-backlight-dpms.service`: cuts hardware backlight power (`pwmchip0/pwm0/enable = 0`) when DPMS is off/idle, and restores brightness immediately upon touching the screen or receiving input.

### 3. Touchscreen Calibration & Auto-Rotation
* **Problem:** Inverted touch coordinates in X11 and no screen rotation upon rotating the device.
* **Solution:**
  * X11 configuration `99-goodix-touch.conf` with precise coordinate transformation matrix (`TransformationMatrix`).
  * Systemd service `medion-autorotate.service` tracking orientation via `monitor-sensor` (`iio-sensor-proxy`), synchronizing `xrandr` screen rotation and `xinput` touchscreen matrix.

### 4. Touch Gestures (Long-Press Right Click & 2-Finger Tap)
* **Problem:** Unable to trigger context menus without a physical mouse.
* **Solution:**
  * Lightweight background daemon `touch-gestures-daemon.py` built on `python3-evdev` and `xdotool`.
  * Holding finger on screen (>0.75s without significant drift) emulates right-click.
  * Fast 2-finger tap also triggers right-click.

### 5. Touch-Friendly Desktop UI (XFCE4)
* Display scaled to 144 DPI (large, readable, fingertip-friendly UI elements).
* `Default-hdpi` window theme with enlarged close/maximize buttons.
* Enlarged top panel height (54px) and larger system tray icons (28px).
* Desktop icons enlarged to 64px with single-click file/folder activation.
* Touchscreen-friendly GTK scrollbars (24px wide) and enlarged hit areas in `gtk.css`.
* Pre-configured `Onboard` on-screen virtual keyboard with English and Ukrainian layouts.

### 6. Wi-Fi and Bluetooth Stability (RTL8723BS)
* Disabled power-saving sleep modes in NetworkManager (`wifi.powersave = 2`), eliminating random disconnects during idle periods.
* Custom touch-friendly Wi-Fi network selector `medion-wifi-selector.py` with desktop shortcut.
* Configured Bluetooth stack (`bluez`, `blueman-applet`).

---

## 📂 Repository Structure

```text
├── install.sh                          # Main automated installation script
├── README.md                           # Project documentation (English)
├── README.uk.md                        # Project documentation (Ukrainian)
├── INSTALL_FROM_ANDROID.md             # Android-to-Debian guide (English)
├── INSTALL_FROM_ANDROID.uk.md          # Android-to-Debian guide (Ukrainian)
├── LICENSE                             # MIT License
├── touchscreen/
│   ├── kernel_driver/                  # Patched Goodix GT9271 kernel module (MMIO reset + config)
│   ├── 99-goodix-touch.conf            # X11 Goodix touch calibration
│   ├── medion-autorotate.sh            # Auto-rotate display & touch script
│   └── medion-autorotate.service       # Systemd auto-rotate service
├── gestures/
│   ├── touch-gestures-daemon.py        # Long-press right click & 2-finger tap daemon
│   └── touch-gestures.service          # Systemd touch gestures service
├── audio/
│   ├── snd_soc_sst_bytcr_rt5640.conf   # Kernel quirk 0x40543423 for RT5640
│   ├── HiFi.conf                       # UCM profile with Speaker enabled
│   ├── fix_sound.sh                    # ALSA mixer and amp initialization script
│   └── medion-sound-init.service       # Systemd audio initialization service
├── display/
│   ├── initramfs.modules               # pwm-lpss modules for early boot
│   ├── medion-backlight-dpms.py        # Complete backlight shutdown daemon in idle
│   └── medion-backlight-dpms.service   # Systemd backlight power service
├── network/
│   ├── NetworkManager.conf             # NetworkManager config (managed=true)
│   ├── disable-wifi-powersave.conf     # Wi-Fi power saving disable rule
│   ├── interfaces                      # Clean /etc/network/interfaces
│   ├── medion-wifi-selector.py         # Touch-friendly Wi-Fi GUI
│   └── medion-wifi-selector.desktop    # Desktop shortcut for Wi-Fi GUI
├── ui/
│   ├── apply_touch_ui.sh               # DPI, theme, panel, and icon setup script
│   ├── gtk.css                         # Wide scrollbars and large GTK3 hit areas
│   └── onboard.desktop                 # On-screen keyboard auto-start
└── system/
    ├── grub.default                    # Boot arguments (cstate=1, audio quirk)
    └── blacklist-medion-otg.conf       # Module blacklist configuration
```

---

## 🚀 Installation

### Quick Start (On Already Installed Debian)

If you already have Debian installed on the tablet:

1. Clone the repository on the tablet:
   ```bash
   git clone https://github.com/Trotsvitalya/Medion_Lifetab_P8912_MD-99066.git
   cd Medion_Lifetab_P8912_MD-99066
   ```

2. Run the installer script as `root`:
   ```bash
   sudo chmod +x install.sh
   sudo ./install.sh
   ```

3. Reboot the tablet:
   ```bash
   sudo reboot
   ```

After reboot, the following are fully functional:
* Accurate touch coordinates and automatic screen rotation.
* Loud, clear sound from built-in stereo speakers.
* Complete backlight shutdown when screen sleeps (wake-on-touch).
* Long-press right-click touch emulation.
* Touch-optimized desktop interface with on-screen keyboard.
* Stable Wi-Fi and Bluetooth connectivity.

---

## 📖 Transitioning from Stock Android

If your tablet is still running the original Android 5.0 system and you want to replace it with Debian Linux, follow our comprehensive step-by-step guide:

👉 **[Complete Step-by-Step Transition Guide: Android to Debian](INSTALL_FROM_ANDROID.md)** (English)  
👉 **[Покрокова інструкція: перехід з Android на Debian](INSTALL_FROM_ANDROID.uk.md)** (Українська)

---

## 📄 License

This project is licensed under the [MIT License](LICENSE). You are free to use, modify, and distribute these configurations.
