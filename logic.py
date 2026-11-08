import usb.core
import libusb_package
import wmi
import re

# Ищем мышь
dev = usb.core.find(idVendor=0x30fa, idProduct=0x1701, backend=libusb_package.get_libusb1_backend())

if dev is None:
    raise ValueError("Устройство не найдено!")

print("Устройство найдено, настраиваем конфигурацию...")
dev.set_configuration()


def backlight_off():
    # Выключение подсветки
    cmd_off = [0x07, 0x13, 0x7f, 0x17, 0x00, 0x00, 0x00, 0x00]
    print(f"Отправляем команду: {[hex(x) for x in cmd_off]}")
    try:
        ret = dev.ctrl_transfer(0x21, 0x09, 0x0307, 1, cmd_off)
        print(f"Успех! Отправлено байт: {ret}")
    except Exception as e:
        print(f"Ошибка отправки: {e}")


def backlight_flash_all_colors(velocity):
    # Мигание
    cmd_flash = [0x07, 0x13, 0x7f, velocity, 0x00, 0x00, 0x00, 0x00]
    print(f"Отправляем команду: {[hex(x) for x in cmd_flash]}")
    try:
        ret = dev.ctrl_transfer(0x21, 0x09, 0x0307, 1, cmd_flash)
        print(f"Успех! Отправлено байт: {ret}")
    except Exception as e:
        print(f"Ошибка отправки: {e}")


def backlight_static():
    # Команда статической подсветки
    cmd_static = [0x07, 0x13, 0x7f, 0x40, 0x00, 0x00, 0x00, 0x00]
    print(f"Отправляем команду: {[hex(x) for x in cmd_static]}")
    try:
        ret = dev.ctrl_transfer(0x21, 0x09, 0x0307, 1, cmd_static)
        print(f"Успех! Отправлено байт: {ret}")
    except Exception as e:
        print(f"Ошибка отправки: {e}")


def backlight_click():
    # Реакция на клик
    cmd_static = [0x07, 0x13, 0x7f, 0x08, 0x00, 0x00, 0x00, 0x00]
    print(f"Отправляем команду: {[hex(x) for x in cmd_static]}")
    try:
        ret = dev.ctrl_transfer(0x21, 0x09, 0x0307, 1, cmd_static)
        print(f"Успех! Отправлено байт: {ret}")
    except Exception as e:
        print(f"Ошибка отправки: {e}")


def get_usb_devices_wmi():
    c = wmi.WMI()
    result = []
    # Ищем все PnP-устройства, в ID которых есть VID и PID
    for dev in c.Win32_PnPEntity():
        if dev.DeviceID and "VID_" in dev.DeviceID:
            # Извлекаем VID, PID и MI (интерфейс)
            match = re.search(r"VID_([0-9A-F]{4})&PID_([0-9A-F]{4})(?:&MI_([0-9A-F]{2}))?", dev.DeviceID)
            if match:
                vid = int(match.group(1), 16)
                pid = int(match.group(2), 16)
                mi = int(match.group(3), 16) if match.group(3) else None
                result.append({
                    "vid": vid,
                    "pid": pid,
                    "mi": mi,
                    "name": dev.Name,
                    "device_id": dev.DeviceID
                })
    return result
