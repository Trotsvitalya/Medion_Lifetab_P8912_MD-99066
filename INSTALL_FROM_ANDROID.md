# Complete Guide: Transitioning from Stock Android to Debian Linux
## Medion Lifetab P8912 (MD 99066 / MD 99631)

[![Debian](https://img.shields.io/badge/Debian-12%20%2F%2013%20(Trixie)-red.svg)](https://debian.org)
[![UEFI](https://img.shields.io/badge/UEFI-64--bit%20(x86__64)-green.svg)](https://kernel.org)
[![Desktop](https://img.shields.io/badge/Desktop-XFCE4-orange.svg)](https://xfce.org)

> **Languages:** [English](INSTALL_FROM_ANDROID.md) | [Українська](INSTALL_FROM_ANDROID.uk.md)  
> **Repository Overview:** [README.md](README.md) | [README українською](README.uk.md)

This tested, step-by-step guide explains how to replace the obsolete factory Android 5.0 on your **Medion Lifetab P8912** tablet with a modern, responsive, and touch-optimized **Debian GNU/Linux (12 Bookworm / 13 Trixie x86_64)** running the lightweight XFCE4 desktop.

---

## 📌 Confirmed Hardware Facts

Before starting, keep these critical hardware facts in mind:

* **Processor:** 64-bit quad-core Intel Atom Z3735F (Bay Trail-CR).
* **BIOS / UEFI Firmware:** **Native 64-bit UEFI (`x86_64`)**, AMI Aptio CRB.  
  *(Verified directly from running system: `cat /sys/firmware/efi/fw_platform_size` returns `64`; the bootloader is native `grub-efi-amd64` / `BOOTX64.EFI`). You do **NOT** need any 32-bit UEFI `bootia32.efi` workarounds!*
* **Internal Storage:** 32 GB eMMC, detected by Linux as `/dev/mmcblk1`.
* **RAM:** 2 GB DDR3L-RS.

---

## 🧰 Requirements

1. **Medion Lifetab P8912** tablet (charged to at least 70%).
2. Standard **USB flash drive** (4 GB or larger).
3. **USB OTG cable** (Micro-USB male to USB Type-A female).
4. **USB Hub with a USB keyboard** (essential: the touch screen is uncalibrated during the Debian installer, so navigation using keyboard arrow keys and Enter is required).
5. A computer to write the Debian installation image.

---

## Step 1: Create a Standard 64-bit Debian Installation USB Drive

Because the tablet features a full 64-bit UEFI, you can use any standard 64-bit Debian `amd64` ISO:

1. Download the official **Debian Netinst amd64** image (Debian 12 Bookworm or Debian 13 Trixie):
   * Official non-free-firmware netinst ISO is recommended so the RTL8723BS Wi-Fi firmware is included out of the box.
2. Flash using **Rufus** (Windows):
   * **Device:** Your USB flash drive.
   * **Boot selection:** Select the downloaded Debian `.iso` file.
   * **Partition scheme:** `GPT`.
   * **Target system:** `UEFI (non CSM)`.
   * **File system:** `FAT32`.
   * Click **START** (write in ISO mode when prompted).
3. *(Alternative on Linux/macOS)*: Use `dd`:
   ```bash
   sudo dd if=debian-13-amd64-netinst.iso of=/dev/sdX bs=4M status=progress oflag=sync
   ```

---

## Step 2: Access the Tablet Boot Menu

1. Power off the tablet completely.
2. Connect your USB flash drive and USB keyboard to the tablet via the OTG cable and USB hub.
3. Press the **Power button**, and immediately **tap `F7` repeatedly** on your USB keyboard (or `Esc` / `F12`).
   * *Alternative without keyboard:* On the powered-off tablet, hold **`Volume UP` + `Power`** until the Droidboot menu appears, then use volume keys to select Boot / USB.
   * *Alternative from booted Android:* Connect to a PC and run `adb reboot bootloader`.
4. The blue **Aptio Setup / Please select boot device** menu will appear on screen.
5. Select your USB drive (for example: `UEFI: USB Flash Drive, Partition 1`).
6. The standard **Debian GRUB** boot screen will load.

---

## Step 3: Install Debian Linux

1. In the GRUB menu, select **"Install"** or **"Graphical install"** and press `Enter`.
2. Choose your language, country, and keyboard layout.
3. **Network Configuration (Wi-Fi):**
   * The installer detects the built-in Realtek RTL8723BS wireless chip as `wlan0`.
   * Select your Wi-Fi network and enter your password.
4. **User Accounts:**
   * Enter a password for the `root` administrator.
   * Create a standard user account (e.g. `medion`) and set a password.
5. **Disk Partitioning (Internal eMMC):**
   * Select **"Guided - use entire disk"**.
   * Select the internal eMMC drive: **`MMC/SD card #2 (mmcblk1)`** (~29–32 GB).  
     *(⚠️ CAUTION: Do not accidentally select your USB flash drive `/dev/sda`!)*
   * Choose **"All files in one partition"**.
   * The installer creates the verified partition layout:
     1. ESP partition (`/dev/mmcblk1p1`) ~1 GB (FAT32, mount point `/boot/efi`).
     2. Root partition (`/dev/mmcblk1p2`) ~26.7 GB (ext4, mount point `/`).
     3. Swap partition (`/dev/mmcblk1p3`) ~1.5 GB (swap).
   * Confirm writing changes to disk: **Yes**.
6. **Package Selection:**
   * Select **`Debian desktop environment`** -> **`XFCE`** (recommended: lightweight, fast on Bay Trail, uses ~350MB RAM).
   * Select **`SSH server`** (strongly recommended for remote shell administration).
   * Select **`standard system utilities`**.
7. **Bootloader Installation:**
   * The installer automatically installs 64-bit `grub-efi-amd64` into the `/boot/efi` partition.
8. Click **Continue** and unplug the USB flash drive. The tablet will reboot directly into Debian.

---

## Step 4: Apply Hardware Fixes and Touch UI Optimization

On first boot, vanilla Debian runs in a basic uncalibrated state:
* The display is oriented sideways and touch coordinates are inverted.
* Audio from internal speakers is silent (due to RT5640 DMI quirk mismatch).
* Display backlight stays powered on when idle (Intel LPSS PWM driver missing from initramfs).
* UI buttons and scrollbars are too small for an 8.9" FullHD display.

To resolve all these issues with a single automated installer:

1. Log into your tablet (or connect via SSH from your computer: `ssh medion@<TABLET_IP>`).
2. Clone this repository:
   ```bash
   git clone https://github.com/Trotsvitalya/Medion_Lifetab_P8912_MD-99066.git
   cd Medion_Lifetab_P8912_MD-99066
   ```
3. Run the automated installer as `root`:
   ```bash
   sudo chmod +x install.sh
   sudo ./install.sh
   ```
4. **What the installer does automatically:**
   * Calibrates Goodix GT9271 touch coordinates and starts the KXTJ9 sensor auto-rotation daemon.
   * Configures audio quirk `0x40543423` (SSP0_AIF1), installs ALSA UCM speaker profile, and unblocks amplifiers.
   * Injects PWM drivers into `initramfs`, enabling complete backlight shutdown in idle and wake-on-touch.
   * Installs touch gestures daemon: long-press (>0.75s) right-click and 2-finger tap.
   * Disables RTL8723BS Wi-Fi power-saving mode to eliminate sleep disconnects.
   * Scales desktop UI to 144 DPI, thickens scrollbars to 24px, and enables the Onboard on-screen virtual keyboard.
5. Reboot the tablet:
   ```bash
   sudo reboot
   ```

---

## 🎉 Done!

Your Medion Lifetab P8912 is now a fully functional, autonomous Linux tablet with fast touch response, auto-rotation, stereo sound, proper display sleep management, and a clean desktop environment.
