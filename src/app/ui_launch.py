import os.path, json, tkinter as tk
from tkinter import StringVar, BooleanVar, ttk
from services.audio_service import AudioService
from app.ui_chat_window import DialogueWindow

"""
Launches the Baxconnect UI. Shows the settings window. 
All settings will be saved after a successful connection and loaded upon starting the program anew.
"""

def get_connection_ip():
    return f"{connect_to_var1.get()}.{connect_to_var2.get()}.{connect_to_var3.get()}.{connect_to_var4.get()}"

def get_user_ip():
    return f"{ip_entry_var1.get()}.{ip_entry_var2.get()}.{ip_entry_var3.get()}.{ip_entry_var4.get()}"

def get_port():
    return int(port_entry_var.get())

def save_json():
    data = {"ip_entry": get_user_ip(), "connect_to_entry": get_connection_ip(),
            "port": get_port(), "device": output_device_box.current()}

    with open("../src/app/data/connection_data.json", "w") as json_f:
        json.dump(data, json_f, indent="\t")

def load_json():
    if os.path.exists("../src/app/data/connection_data.json"):
        with open("../src/app/data/connection_data.json") as json_f:
            data = json.load(json_f)
            ip_entry_string = str(data["ip_entry"]).split('.')
            connect_to_string = str(data["connect_to_entry"]).split('.')
            ip_entry_var1.set(ip_entry_string[0])
            ip_entry_var2.set(ip_entry_string[1])
            ip_entry_var3.set(ip_entry_string[2])
            ip_entry_var4.set(ip_entry_string[3])

            connect_to_var1.set(connect_to_string[0])
            connect_to_var2.set(connect_to_string[1])
            connect_to_var3.set(connect_to_string[2])
            connect_to_var4.set(connect_to_string[3])

            port_entry_var.set(data["port"])

            output_device_box.current(data["device"]) if len(audio_serv.get_recording_devices()) > data["device"] else output_device_box.current(0)

root = tk.Tk()
root.title("Baxconnect")
icon = tk.PhotoImage(file="../src/app/img/logo.png")
root.iconphoto(True, icon)
root.wm_resizable(width=False, height=False)

audio_serv = AudioService(recording_method="auto")
devices = audio_serv.get_recording_devices()
chosen_device = StringVar(value=devices[0])

entries_frame = tk.LabelFrame(root, text="Connection Settings", width=325, height=100, padx=10, pady=3)
entries_frame.pack(padx=5, pady=0)
connect_button_frame = tk.Frame(root, width=325, height=100)
connect_button_frame.pack(padx=10, pady=5, side="left")

# Entries for user local IP
ip_entry_var1 = StringVar(value="000")
ip_entry_var2 = StringVar(value="000")
ip_entry_var4 = StringVar(value="000")
ip_entry_var3 = StringVar(value="000")

ip_entry1 = tk.Entry(entries_frame, width=3, justify="right", textvariable=ip_entry_var1)
ip_entry2 = tk.Entry(entries_frame, width=3, justify="right", textvariable=ip_entry_var2)
ip_entry3 = tk.Entry(entries_frame, width=3, justify="right", textvariable=ip_entry_var3)
ip_entry4 = tk.Entry(entries_frame, width=3, justify="right", textvariable=ip_entry_var4)

# Entries for destination IP
connect_to_var1 = StringVar(value="000")
connect_to_var2 = StringVar(value="000")
connect_to_var3 = StringVar(value="000")
connect_to_var4 = StringVar(value="000")

connect_to_entry1 = tk.Entry(entries_frame, width=3, justify="right", textvariable=connect_to_var1)
connect_to_entry2 = tk.Entry(entries_frame, width=3, justify="right", textvariable=connect_to_var2)
connect_to_entry3 = tk.Entry(entries_frame, width=3, justify="right", textvariable=connect_to_var3)
connect_to_entry4 = tk.Entry(entries_frame, width=3, justify="right", textvariable=connect_to_var4)

# Port entry
port_entry_var = StringVar(value="12345")
port_entry = tk.Entry(entries_frame, width=5, justify="right", textvariable=port_entry_var)

# Placing elements on screen
tk.Label(entries_frame, text="Your IP: ").place(x=0, y=0)
ip_entry1.place(x=80, y=0)
tk.Label(entries_frame, text=".").place(x=101, y=0)
ip_entry2.place(x=110, y=0)
tk.Label(entries_frame, text=".").place(x=131, y=0)
ip_entry3.place(x=140, y=0)
tk.Label(entries_frame, text=".").place(x=161, y=0)
ip_entry4.place(x=170, y=0)

tk.Label(entries_frame, text="Connect to: ").place(x=0, y=25)
connect_to_entry1.place(x=80, y=25)
tk.Label(entries_frame, text=".").place(x=101, y=25)
connect_to_entry2.place(x=110, y=25)
tk.Label(entries_frame, text=".").place(x=131, y=25)
connect_to_entry3.place(x=140, y=25)
tk.Label(entries_frame, text=".").place(x=161, y=25)
connect_to_entry4.place(x=170, y=25)
tk.Label(entries_frame, text="Port: ").place(x=200, y=25)
port_entry.place(x=235, y=25)

# Audio input device elements
tk.Label(entries_frame, text="Input device: ").place(x=0, y=50)
output_device_box = ttk.Combobox(entries_frame, textvariable=chosen_device, values=devices, width=len(devices[0]))
output_device_box.place(x=80, y=50)

# Connect button
def connect():
    save_json()
    audio_serv.set_recording_device(output_device_box.current())
    connect_button.configure(state="disabled", text="Running")
    DialogueWindow(audio_service=audio_serv, offline_mode=offline_var.get(), ip=get_connection_ip(),
                                  port=get_port(), connect_button=connect_button)

connect_button = tk.Button(connect_button_frame, text="Connect", command=connect)

offline_var = BooleanVar(value=True)
offline_checkbutton = tk.Checkbutton(connect_button_frame, text="Offline Mode", variable=offline_var)
connect_button.grid(row=0, column=0)
offline_checkbutton.grid(row=0, column=1, padx=10)

# Initializing the application
def start():
    load_json()
    root.mainloop()