import subprocess


def get_devices():
    listdevice = []
    devices = str(subprocess.check_output("adb devices | more +1", shell=True, encoding="utf-8")).splitlines()
    for device in devices:
        if device != '' and "offline" not in device:
            listdevice.append(device.split('device')[0].strip())
    return listdevice