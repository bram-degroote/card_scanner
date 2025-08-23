import time
from evdev import InputDevice, list_devices


def find_and_grab_device(status_box=None, match_keywords=("usb", "scanner")):
    """
    Function to continuously search for a device in IO that contains a keyword. When a IO device contains
    the keyword, the device is grabbed. This means the device can only output to the script.

    Parameters:
        status_box: Optional StatusBox instance to display UI updates.
        match_keywords: Tuple of keywords used to identify the scanner by name.
    Returns:
        return: Grabbed InputDevice instance.
    """
    while True:
        devices = [InputDevice(path) for path in list_devices()]
        for device in devices:
            if any(keyword in device.name.lower() for keyword in match_keywords):
                try:
                    device.grab()
                    if status_box:
                        status_box.update_status(f"✅ Scanner: {device.name}", bg="green")
                    return device
                except OSError:
                    if status_box:
                        status_box.update_status(f"[ERROR] Grab failed: {device.name}", bg="red")
                    time.sleep(2)
                    continue
        if status_box:
            status_box.update_status("⏳ Waiting for scanner...", bg="gray")
        time.sleep(2)
