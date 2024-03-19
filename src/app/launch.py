import threading
import json
import tkinter as tk
import tkinter.font as tkFont
from tkinter import StringVar, BooleanVar, ttk
from src.services.audio_service import AudioService
from src.services.main_chat_service import MainService
from dialogue import DialogueWindow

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

    with open("data.json", "w") as json_f:
        json.dump(data, json_f)

def load_json():
    with open("data.json") as json_f:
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
icon = tk.PhotoImage(file="logo.png")
root.iconphoto(True, icon)
root.wm_resizable(width=False, height=False)
tkFont.nametofont("TkDefaultFont").configure(size=12, family="Segoe UI")
tkFont.nametofont("TkTextFont").configure(size=10, family="Segoe UI")

audio_serv = AudioService(recording_method="auto")
devices = audio_serv.get_recording_devices()
chosen_device = StringVar(value=devices[0])
dialogue_win: DialogueWindow

entries_frame = tk.LabelFrame(root, text="Connection Settings", width=365, height=125, padx=10, pady=3)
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
ip_entry1.place(x=95, y=3)
tk.Label(entries_frame, text=".").place(x=120, y=3)
ip_entry2.place(x=126, y=3)
tk.Label(entries_frame, text=".").place(x=150, y=0)
ip_entry3.place(x=156, y=3)
tk.Label(entries_frame, text=".").place(x=180, y=0)
ip_entry4.place(x=186, y=3)

tk.Label(entries_frame, text="Connect to: ").place(x=0, y=30)
connect_to_entry1.place(x=95, y=33)
tk.Label(entries_frame, text=".").place(x=120, y=30)
connect_to_entry2.place(x=126, y=33)
tk.Label(entries_frame, text=".").place(x=150, y=30)
connect_to_entry3.place(x=156, y=33)
tk.Label(entries_frame, text=".").place(x=180, y=30)
connect_to_entry4.place(x=186, y=33)
tk.Label(entries_frame, text="Port: ").place(x=218, y=30)
port_entry.place(x=263, y=33)

# Audio input device elements
tk.Label(entries_frame, text="Input device: ").place(x=0, y=60)
output_device_box = ttk.Combobox(entries_frame, textvariable=chosen_device, values=devices, width=len(devices[0]))
output_device_box.place(x=95, y=63)

# Connect button
def connect():
    save_json()
    audio_serv.set_recording_device(output_device_box.current())
    connect_button.configure(state="disabled", text="Connected")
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

start()