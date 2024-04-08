import os.path, tkinter as tk
from tkinter import StringVar, BooleanVar, ttk
from services.audio_service import AudioService
import socket, json


def get_connection_ip():
    return f"{connect_to_var1.get()}.{connect_to_var2.get()}.{connect_to_var3.get()}.{connect_to_var4.get()}"

def get_port():
    return int(port_entry_var.get())

def load_json():
    if os.path.exists("../src/app/data/connection_data.json"):
        with open("../src/app/data/connection_data.json") as json_f:
            data = json.load(json_f)
            connect_to_string = str(data["connect_to_entry"]).split('.')

            connect_to_var1.set(connect_to_string[0])
            connect_to_var2.set(connect_to_string[1])
            connect_to_var3.set(connect_to_string[2])
            connect_to_var4.set(connect_to_string[3])

            port_entry_var.set(data["port"])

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

# Entries for destination IP
connect_to_var1 = StringVar(value="000")
connect_to_var2 = StringVar(value="000")
connect_to_var3 = StringVar(value="000")
connect_to_var4 = StringVar(value="000")

connect_to_entry1 = tk.Entry(entries_frame, width=3, justify="right", textvariable=connect_to_var1)
connect_to_entry2 = tk.Entry(entries_frame, width=3, justify="right", textvariable=connect_to_var2)
connect_to_entry3 = tk.Entry(entries_frame, width=3, justify="right", textvariable=connect_to_var3)
connect_to_entry4 = tk.Entry(entries_frame, width=3, justify="right", textvariable=connect_to_var4)

# Duration entry
duration_var = StringVar(value="0")
duration_entry = tk.Entry(entries_frame, width=3, justify="right", textvariable=duration_var)

# Port entry
port_entry_var = StringVar(value="12345")
port_entry = tk.Entry(entries_frame, width=5, justify="right", textvariable=port_entry_var)

# Emotion combobox
emotions = [None, "happy", "confused", "sad", "angry", "neutral", "greeting"]
emotions_var = StringVar(value=emotions[0])
emotions_combo = ttk.Combobox(entries_frame, textvariable=emotions_var, values=emotions, width=8)

# Command combobox
commands = [None, "greeting", "out_of_scope", "stop", "repeat", "describe_image"]
commands_var = StringVar(value=commands[0])
commands_combo = ttk.Combobox(entries_frame, textvariable=commands_var, values=commands, width=8)

# Face combobox
faces = [None, "happy", "confused", "sad", "angry", "neutral", "think", "hear", "wait", "into_outro", "image", "greeting"]
faces_var = StringVar(value=emotions[0])
faces_combo = ttk.Combobox(entries_frame, textvariable=faces_var, values=faces, width=8)

# Placing elements on screen
tk.Label(entries_frame, text="Connect to: ").place(x=0, y=0)
connect_to_entry1.place(x=80, y=0)
tk.Label(entries_frame, text=".").place(x=101, y=0)
connect_to_entry2.place(x=110, y=0)
tk.Label(entries_frame, text=".").place(x=131, y=0)
connect_to_entry3.place(x=140, y=0)
tk.Label(entries_frame, text=".").place(x=161, y=0)
connect_to_entry4.place(x=170, y=0)
tk.Label(entries_frame, text="Port: ").place(x=200, y=0)
port_entry.place(x=235, y=0)

tk.Label(entries_frame, text="Duration: ").place(x=0, y=25)
duration_entry.place(x=60, y=25)
tk.Label(entries_frame, text="Emotion: ").place(x=0, y=50)
emotions_combo.place(x=60, y=50)
tk.Label(entries_frame, text="Command: ").place(x=140, y=25)
commands_combo.place(x=220, y=25)
tk.Label(entries_frame, text="Face: ").place(x=140, y=50)
faces_combo.place(x=220, y=50)

# Connect button
connection_socket: socket
def connect():
    global connection_socket
    connection_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        connection_socket.connect((get_connection_ip(), get_port()))
        connect_button.configure(state="disabled", text="Running")
        send_button.grid(row=0, column=1)
    except Exception as e:
        pass

def send_to_server(emotion=None, command=None, face=None, duration=0):
    global connection_socket
    connection_socket.sendall(bytes(
        json.dumps({"emotion": emotions_var.get(), "command": commands_var.get(),
                    "audio_duration": int(duration_var.get()), "face": faces_var.get()}), 'utf-8'))

connect_button = tk.Button(connect_button_frame, text="Connect", command=connect)
send_button = tk.Button(connect_button_frame, text="Send", command=send_to_server)

offline_var = BooleanVar(value=True)
connect_button.grid(row=0, column=0)

connection_socket: socket

# Initializing the application
if __name__ == "__main__":
    load_json()
    root.mainloop()
