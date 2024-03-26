#!/usr/bin/python3

import threading
import json
import sys
import tkinter as tk
import tkinter.font as tkFont
from tkinter import StringVar, BooleanVar, ttk
from services.audio_service import AudioService
from services.main_chat_service import MainService
from app.chat import DialogueWindow

def get_connection_ip():
    return f"{connect_to_var1.get()}.{connect_to_var2.get()}.{connect_to_var3.get()}.{connect_to_var4.get()}"

def get_user_ip():
    return f"{ip_entry_var1.get()}.{ip_entry_var2.get()}.{ip_entry_var3.get()}.{ip_entry_var4.get()}"

def get_port():
    return f"{port_entry_var.get()}"

def save_json():
    data = json.dumps({"ip_entry": get_user_ip(),
                       "connect_to_entry": get_connection_ip(),
                       "port": get_port(),
                       "device": output_device_box.current()})

    with open("app/data.json", "w") as json_f:
        json.dump(data, json_f)

def load_json():
    with open("app/data.json") as json_f:
        data = json.loads(json.load(json_f))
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
        output_device_box.current(data["device"])

root = tk.Tk()
root.title("Baxconnect")
icon = tk.PhotoImage(file="app/logo.png")
root.iconphoto(True, icon)
root.wm_resizable(width=False, height=False)

audio_serv = AudioService(recording_method="auto")
devices = audio_serv.get_recording_devices()
chosen_device = StringVar(value=devices[0])
dialogue_win: DialogueWindow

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
    global dialogue_win
    dialogue_win = DialogueWindow(onclose_func=on_dialogue_closing)
    chat_thread = threading.Thread(target=_chat_threading, args=(dialogue_win,), daemon=True)
    chat_thread.start()
    dialogue_win.mainloop()

def on_dialogue_closing():
    global dialogue_win
    connect_button.configure(state="normal", text="Connect")
    dialogue_win.destroy()

connect_button = tk.Button(connect_button_frame, text="Connect", command=connect)

offline_var = BooleanVar(value=True)
offline_checkbutton = tk.Checkbutton(connect_button_frame, text="Offline Mode", variable=offline_var)
connect_button.grid(row=0, column=0)
offline_checkbutton.grid(row=0, column=1, padx=10)

def _chat_threading(dialogue_win):
    main_serv = MainService(audio_service=audio_serv, offline_mode=offline_var.get(), output_win=dialogue_win)
    main_serv.connect(get_connection_ip(), int(get_port()))
    main_serv.run_async()


# Initializing the application
def start():
    load_json()
    root.mainloop()

if __name__ == "__main__":
    args = sys.argv
    output = [x for x in args if "-input" in x]
    if len(output) > 0:
        device = int(output[0][-1])
    else:
        device = 0
    output_device_box.current(device)
    if "-offline" in args or "-o" in args:
        offline_var.set(True)
    if "-nogui" in args or "-ng" in args:
        connect()
    else:
        start()