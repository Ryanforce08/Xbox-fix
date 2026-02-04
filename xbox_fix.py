#!/usr/bin/env python3
import evdev
import uinput
from evdev import InputDevice, categorize, ecodes

# Button remapping: source event code -> target event code
BUTTON_MAP = {
    ecodes.BTN_A: uinput.BTN_A,
    ecodes.BTN_B: uinput.BTN_B,
    ecodes.BTN_X: uinput.BTN_X,
    ecodes.BTN_Y: uinput.BTN_Y,
    ecodes.BTN_TL: uinput.BTN_TL,
    ecodes.BTN_TR: uinput.BTN_TR,
    ecodes.BTN_SELECT: uinput.BTN_SELECT,
    ecodes.BTN_START: uinput.BTN_START,
    ecodes.BTN_THUMBL: uinput.BTN_THUMBL,
    ecodes.BTN_THUMBR: uinput.BTN_THUMBR,
}

# Axis remapping: source event code -> (target code, transform function)
# Transform function can modify the value (e.g., invert, scale)
AXIS_MAP = {
    ecodes.ABS_X: (uinput.ABS_X, lambda v: v),
    ecodes.ABS_Y: (uinput.ABS_Y, lambda v: -v),
    ecodes.ABS_RX: (uinput.ABS_RY, lambda v: v),
    ecodes.ABS_RY: (uinput.ABS_RZ, lambda v: -v),
    ecodes.ABS_Z: (uinput.ABS_Z, lambda v: v),
    ecodes.ABS_RZ: (uinput.ABS_RX, lambda v: v),
    ecodes.ABS_HAT0X: (uinput.ABS_HAT0X, lambda v: v),
    ecodes.ABS_HAT0Y: (uinput.ABS_HAT0Y, lambda v: v),
}
print(
    ecodes.ABS_X,
    ecodes.ABS_Y,
    ecodes.ABS_RY,
    ecodes.ABS_RZ,
    ecodes.ABS_Z,
    ecodes.ABS_RX,
)


XBOX_NAMES = ["Xbox", "Microsoft X-Box", "X-Box", "XBOX 360", "XBOX ONE"]


def find_xbox_controller():
    devices = [InputDevice(path) for path in evdev.list_devices()]
    for dev in devices:
        if any(name.lower() in dev.name.lower() for name in XBOX_NAMES):
            return dev
    return None


def create_virtual_controller():
    events = (
        uinput.BTN_A,
        uinput.BTN_B,
        uinput.BTN_X,
        uinput.BTN_Y,
        uinput.BTN_TL,
        uinput.BTN_TR,
        uinput.BTN_SELECT,
        uinput.BTN_START,
        uinput.BTN_THUMBL,
        uinput.BTN_THUMBR,
        # Correct analog axis ranges for Xbox controllers
        uinput.ABS_X + (-32768, 32767, 0, 0),
        uinput.ABS_Y + (-32768, 32767, 0, 0),
        uinput.ABS_RX + (-1023, 1023, 0, 0),
        uinput.ABS_RY + (-32768, 32767, 0, 0),
        uinput.ABS_Z + (-1023, 1023, 0, 0),
        uinput.ABS_RZ + (-32768, 32767, 0, 0),
        uinput.ABS_HAT0X + (-1, 1, 0, 0),
        uinput.ABS_HAT0Y + (-1, 1, 0, 0),
    )
    return uinput.Device(events, name="Xbox Controller (Custom Mapping)")


def main():
    print("Searching for Xbox controller...")
    dev = find_xbox_controller()
    if not dev:
        print("No Xbox controller found.")
        return

    print(f"Found controller: {dev.name} ({dev.path})")
    virt = create_virtual_controller()
    print("Custom remapping active. Press Ctrl+C to stop.")

    try:
        for event in dev.read_loop():
            print(event)
            if event.type == ecodes.EV_KEY:
                if event.code in BUTTON_MAP:
                    target = BUTTON_MAP[event.code]
                    virt.emit(target, event.value)
            elif event.type == ecodes.EV_ABS:
                if event.code in AXIS_MAP:
                    target, transform = AXIS_MAP[event.code]
                    virt.emit(target, transform(event.value))
    except KeyboardInterrupt:
        print("Stopped.")
        virt.destroy()


if __name__ == "__main__":
    main()
