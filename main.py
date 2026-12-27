import platform
import customtkinter as ctk

if platform.system() not in ("Windows", "Linux"):
    app = ctk.CTk()
    app.title("Aceline AGS-C01")
    app.geometry("400x150")
    ctk.CTkLabel(
        app,
        text=f"Не поддерживается на вашем устройстве\n({platform.system()})",
        font=("Arial", 16)
    ).pack(expand=True)
    app.mainloop()
    raise SystemExit

from logic import *

# Настройки внешнего вида (можно менять: "System", "Dark", "Light")
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# Создаём главное окно
app = ctk.CTk()
app.title("Aceline AGS-C01")
app.geometry("400x300")
app.resizable(False, False)

mode_var = ctk.IntVar(value=0)
value_var = ctk.IntVar(value=1)
devices = get_usb_devices_wmi()
usb_devices = [f"{d['name']}(Interface {d['mi']})" for d in devices]

# Глобальная переменная для хранения последнего значения CTkSlider
last_value = 1


def velocity_change(value):
    global last_value
    rounded_value = int(round(value))
    if rounded_value == last_value:
        return
    last_value = rounded_value
    value_var.set(rounded_value)
    velocity_score.configure(text=str(rounded_value))
    if rounded_value == 1:
        backlight_flash_all_colors(0x10)
    elif rounded_value == 2:
        backlight_flash_all_colors(0x11)
    elif rounded_value == 3:
        backlight_flash_all_colors(0x12)
    elif rounded_value == 4:
        backlight_flash_all_colors(0x13)
    elif rounded_value == 5:
        backlight_flash_all_colors(0x14)
    elif rounded_value == 6:
        backlight_flash_all_colors(0x15)


def on_mode_change():
    mode = mode_var.get()
    if mode == 1:
        flash_velocity.configure(state="disabled", button_color="grey", progress_color="grey")
        print("Выбран: Off mod")
        backlight_off()
    elif mode == 2:
        flash_velocity.configure(state="disabled", button_color="grey", progress_color="grey")
        print("Выбран: Static mod")
        backlight_static()
    elif mode == 3:
        flash_velocity.configure(state="normal", button_color="#3B8ED0", progress_color="#1F6AA5")
        print("Выбран: Flash all colors mod")
        backlight_flash_all_colors(0x10)
    elif mode == 4:
        flash_velocity.configure(state="disabled", button_color="grey", progress_color="grey")
        print("Выбран: Upon click mod")
        backlight_click()


def make_radio(text, value, y_pos):
    rb = ctk.CTkRadioButton(
         master=frame_for_radiobutton,
         text=text,
         variable=mode_var,
         value=value,
         command=on_mode_change,
         radiobutton_width=15,
         radiobutton_height=15
    )
    rb.place(x=20, y=y_pos)
    return rb


# FRAME FOR REPLACE DRIVER
frame_for_replace_driver = ctk.CTkFrame(
    master=app,
    width=392,
    height=143
)

frame_for_replace_driver.pack_propagate(False)
frame_for_replace_driver.place(x=4, y=5)

interface_choose = ctk.CTkComboBox(
    master=frame_for_replace_driver,
    width=372,
    height=20,
    values=usb_devices,
    font=("Arial", 12)
)
interface_choose.place(x=10, y=10)

if platform.system() != "Windows":
    interface_choose.configure(
        values=["hidraw (Функционал смены интерфейса пока не добавлен)"])
    interface_choose.set("hidraw (Функционал смены интерфейса пока не добавлен)")
    interface_choose.configure(state="disabled")

# FRAME FOR RADIOBUTTON
frame_for_radiobutton = ctk.CTkFrame(
    master=app,
    width=195,
    height=143
)
frame_for_radiobutton.pack_propagate(False)
frame_for_radiobutton.place(x=4, y=152)

off = make_radio("Off mod", 1, 20)
static = make_radio("Static mod", 2, 50)
flash_all_colors = make_radio("Flash all colors mod", 3, 80)
click = make_radio("Upon click mod", 4, 110)


# FRAME FOR VELOCITY FLESH ALL COLORS
frame_for_velocity = ctk.CTkFrame(
    master=app,
    width=195,
    height=143
)
frame_for_velocity.pack_propagate(False)
frame_for_velocity.place(x=202, y=152)

flash_velocity = ctk.CTkSlider(
    master=frame_for_velocity,
    width=140,
    height=10,
    from_=1,
    to=6,
    number_of_steps=5,
    command=velocity_change,
    variable=value_var,
    state="disabled",
    button_color="grey",
    progress_color="grey"
)
flash_velocity.place(x=20, y=85)

velocity_score = ctk.CTkLabel(
    master=frame_for_velocity,
    width=10,
    height=10,
    textvariable=value_var
)
velocity_score.place(x=166, y=82)

# Запуск главного цикла
app.mainloop()
