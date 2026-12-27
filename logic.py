import platform
import re

if platform.system() == "Windows":
    import usb.core
    import libusb_package
    import wmi
elif platform.system() == "Linux":
    import os
    import glob
else:
    os_supported = False
    raise RuntimeError(
        f"Ваша операционная система ({platform.system()}) не поддерживается. "
        "Поддерживаются только Windows и Linux."
    )

"""
===================================================
Инициализация устройства
===================================================
"""

if platform.system() == "Windows":
    dev = usb.core.find(
        idVendor=0x30fa,
        idProduct=0x1701, 
        backend=libusb_package.get_libusb1_backend()
    )

    if dev is None:
        raise ValueError("Устройство не найдено!")

    print("Устройство найдено, настраиваем конфигурацию...")
    dev.set_configuration()


    def send_command(cmd):
        try:
            ret = dev.ctrl_transfer(0x21, 0x09, 0x0307, 1, cmd)
            print(f"Успех! Отправлено байт: {ret}")
        except Exception as e:
            print(f"Ошибка отправки: {e}")
elif platform.system() == "Linux":
    def find_hidraw_path():
        for node in glob.glob("/dev/hidraw*"):
            name = os.path.basename(node)
            uevent = f"/sys/class/hidraw/{name}/device/uevent"
            try:
                with open(uevent) as f:
                    content = f.read().upper()
                    if "30FA" in content and "1701" in content:
                        return node
            except OSError:
                pass
        return None

    HIDRAW_PATH = find_hidraw_path()
    if HIDRAW_PATH is None:
        raise ValueError("hidraw-устройство не найдено! Проверьте udev-правило и подключение мыши.")

    print(f"Найдено hidraw-устройство: {HIDRAW_PATH}")

    def send_command(cmd):
        try:
            fd = os.open(HIDRAW_PATH, os.O_RDWR)
            os.write(fd, bytes(cmd))
            os.close(fd)
            print(f"Успех! Отправлено байт: {len(cmd)}")
        except Exception as e:
            print(f"Ошибка отправки: {e}")


"""
===================================================
Команды подсветки
===================================================
"""


def backlight_off():
    # Выключение подсветки
    cmd_off = [0x07, 0x13, 0x7f, 0x17, 0x00, 0x00, 0x00, 0x00]
    print(f"Отправляем команду: {[hex(x) for x in cmd_off]}")
    send_command(cmd_off)


def backlight_flash_all_colors(velocity):
    # Мигание
    cmd_flash = [0x07, 0x13, 0x7f, velocity, 0x00, 0x00, 0x00, 0x00]
    print(f"Отправляем команду: {[hex(x) for x in cmd_flash]}")
    send_command(cmd_flash)



def backlight_static():
    # Команда статической подсветки
    cmd_static = [0x07, 0x13, 0x7f, 0x40, 0x00, 0x00, 0x00, 0x00]
    print(f"Отправляем команду: {[hex(x) for x in cmd_static]}")
    send_command(cmd_static)


def backlight_click():
    # Реакция на клик
    cmd_click = [0x07, 0x13, 0x7f, 0x08, 0x00, 0x00, 0x00, 0x00]
    print(f"Отправляем команду: {[hex(x) for x in cmd_click]}")
    send_command(cmd_click)


"""
===================================================
WMI только для Windows
===================================================
"""


def get_usb_devices_wmi():
    if platform.system() != "Windows":
        return []
    c = wmi.WMI()
    result = []
    # Ищем все PnP-устройства, в ID которых есть VID и PID
    for d in c.Win32_PnPEntity():
        if d.DeviceID and "VID_" in d.DeviceID:
            # Извлекаем VID, PID и MI (интерфейс)
            match = re.search(
                r"VID_([0-9A-F]{4})&PID_([0-9A-F]{4})(?:&MI_([0-9A-F]{2}))?", d.DeviceID)
            if match:
                vid = int(match.group(1), 16)
                pid = int(match.group(2), 16)
                mi = int(match.group(3), 16) if match.group(3) else None
                result.append({
                    "vid": vid,
                    "pid": pid,
                    "mi": mi,
                    "name": d.Name,
                    "device_id": d.DeviceID
                })
    return result