import math
import time
import threading
import subprocess
import evdev
from evdev import ecodes

X_ENV = {
    "DISPLAY": ":0",
    "XAUTHORITY": "/home/medion/.Xauthority",
    "PATH": "/usr/local/bin:/usr/bin:/bin"
}

HOLD_TIME = 0.75  # seconds
MOVE_THRESHOLD = 45  # pixels in raw touch coords

class TouchGestureDaemon:
    def __init__(self):
        self.device = self._find_touch_device()
        self.timer = None
        self.touch_active = False
        self.start_x = 0
        self.start_y = 0
        self.current_x = 0
        self.current_y = 0
        self.slots = {}
        self.active_slot = 0
        self.right_clicked = False
        self.two_finger_start = 0

    def _find_touch_device(self):
        for path in evdev.list_devices():
            try:
                dev = evdev.InputDevice(path)
                if "goodix" in dev.name.lower() or "touchscreen" in dev.name.lower():
                    print(f"Found touch device: {dev.name} at {path}")
                    return dev
            except Exception:
                pass
        return evdev.InputDevice("/dev/input/event2")

    def trigger_long_press(self):
        if not self.touch_active:
            return
        self.right_clicked = True
        print(f"Triggering Long Press Right-Click at ({self.current_x}, {self.current_y})")
        try:
            # 1. Release Left Mouse button so drag doesn't occur
            subprocess.run(["xdotool", "mouseup", "1"], env=X_ENV, timeout=1)
            # 2. Trigger Right Click (Button 3)
            subprocess.run(["xdotool", "click", "3"], env=X_ENV, timeout=1)
        except Exception as e:
            print("Error triggering right click:", e)

    def trigger_two_finger_tap(self):
        print("Triggering 2-finger Tap Right-Click")
        try:
            subprocess.run(["xdotool", "mouseup", "1"], env=X_ENV, timeout=1)
            subprocess.run(["xdotool", "click", "3"], env=X_ENV, timeout=1)
        except Exception as e:
            print("Error triggering 2-finger right click:", e)

    def run(self):
        print(f"Listening on {self.device.path} ({self.device.name})...")
        for event in self.device.read_loop():
            if event.type == ecodes.EV_ABS:
                if event.code == ecodes.ABS_MT_SLOT:
                    self.active_slot = event.value
                elif event.code == ecodes.ABS_MT_TRACKING_ID:
                    if event.value != -1:
                        self.slots[self.active_slot] = True
                        if len(self.slots) == 2:
                            self.two_finger_start = time.time()
                    else:
                        self.slots.pop(self.active_slot, None)
                        if self.two_finger_start > 0:
                            if time.time() - self.two_finger_start < 0.4:
                                self.trigger_two_finger_tap()
                            self.two_finger_start = 0

                elif event.code == ecodes.ABS_MT_POSITION_X:
                    self.current_x = event.value
                    if self.touch_active and self.timer and self.active_slot == 0:
                        dist = math.hypot(self.current_x - self.start_x, self.current_y - self.start_y)
                        if dist > MOVE_THRESHOLD:
                            # User moved finger (scrolling / dragging)
                            self.timer.cancel()
                            self.timer = None

                elif event.code == ecodes.ABS_MT_POSITION_Y:
                    self.current_y = event.value
                    if self.touch_active and self.timer and self.active_slot == 0:
                        dist = math.hypot(self.current_x - self.start_x, self.current_y - self.start_y)
                        if dist > MOVE_THRESHOLD:
                            # User moved finger
                            self.timer.cancel()
                            self.timer = None

            elif event.type == ecodes.EV_KEY:
                if event.code == ecodes.BTN_TOUCH:
                    if event.value == 1:
                        # Touch down
                        self.touch_active = True
                        self.right_clicked = False
                        self.start_x = self.current_x
                        self.start_y = self.current_y
                        if self.timer:
                            self.timer.cancel()
                        self.timer = threading.Timer(HOLD_TIME, self.trigger_long_press)
                        self.timer.daemon = True
                        self.timer.start()
                    elif event.value == 0:
                        # Touch up
                        self.touch_active = False
                        if self.timer:
                            self.timer.cancel()
                            self.timer = None

if __name__ == "__main__":
    daemon = TouchGestureDaemon()
    daemon.run()
