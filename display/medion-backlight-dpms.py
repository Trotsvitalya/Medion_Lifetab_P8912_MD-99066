#!/usr/bin/env python3
"""
Medion Lifetab P8912 Backlight & DPMS Power Manager
Ensures display backlight turns COMPLETELY OFF when idle (DPMS off),
and turns back on immediately when active or when the screen is touched.
"""

import os
import sys
import time
import glob
import ctypes
import select
import subprocess

PWM_DIR = '/sys/class/pwm/pwmchip0'
PWM_EXPORT = os.path.join(PWM_DIR, 'export')
PWM0_DIR = os.path.join(PWM_DIR, 'pwm0')
PWM0_ENABLE = os.path.join(PWM0_DIR, 'enable')

XAUTH_PATH = '/home/medion/.Xauthority'
os.environ['DISPLAY'] = ':0'
os.environ['XAUTHORITY'] = XAUTH_PATH

def init_pwm():
    if not os.path.exists(PWM0_DIR):
        try:
            with open(PWM_EXPORT, 'w') as f:
                f.write('0\n')
            time.sleep(0.1)
        except Exception:
            pass
    if os.path.exists(PWM0_ENABLE):
        return True
    return False

def set_backlight(enable: bool):
    try:
        val = '1\n' if enable else '0\n'
        with open(PWM0_ENABLE, 'w') as f:
            f.write(val)
    except Exception:
        pass

def find_touch_device():
    import evdev
    for path in glob.glob('/dev/input/event*'):
        try:
            dev = evdev.InputDevice(path)
            if 'goodix' in dev.name.lower():
                return dev
        except Exception:
            pass
    return None

def main():
    if not init_pwm():
        sys.stderr.write("PWM chip0 not available, exiting.\n")
        sys.exit(1)

    try:
        x11 = ctypes.CDLL('libX11.so.6')
        xext = ctypes.CDLL('libXext.so.6')
    except Exception as e:
        sys.stderr.write(f"Failed to load X11 libraries: {e}\n")
        sys.exit(1)

    display = None
    touch_dev = find_touch_device()
    touch_fd = touch_dev.fd if touch_dev else -1

    current_backlight_state = True
    level = ctypes.c_uint16()
    state = ctypes.c_uint8()

    while True:
        # Connect to X display if needed
        if not display:
            try:
                display = x11.XOpenDisplay(b':0')
            except Exception:
                display = None
            if not display:
                time.sleep(1)
                continue

        # Check DPMS info
        try:
            res = xext.DPMSInfo(display, ctypes.byref(level), ctypes.byref(state))
            if res != 0 and state.value != 0:
                is_off = (level.value != 0)  # 0 is DPMSModeOn, 1=Standby, 2=Suspend, 3=Off
                if is_off and current_backlight_state:
                    set_backlight(False)
                    current_backlight_state = False
                elif not is_off and not current_backlight_state:
                    set_backlight(True)
                    current_backlight_state = True
        except Exception:
            display = None

        # Wait for touch input or 0.3s timeout
        r_list = []
        if touch_dev and touch_fd >= 0:
            r_list.append(touch_fd)

        try:
            r, _, _ = select.select(r_list, [], [], 0.3)
            if r and touch_dev and touch_fd in r:
                try:
                    for _ in touch_dev.read():
                        pass
                except Exception:
                    pass

                # If screen was off, wake it up!
                if not current_backlight_state:
                    set_backlight(True)
                    current_backlight_state = True
                    subprocess.run(
                        ["xset", "-display", ":0", "dpms", "force", "on"],
                        env={"XAUTHORITY": XAUTH_PATH, "DISPLAY": ":0"},
                        capture_output=True
                    )
        except Exception:
            time.sleep(0.3)

if __name__ == '__main__':
    main()
