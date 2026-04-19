import random
import tkinter as tk
import threading
from tkinter import StringVar
from tkinter.scrolledtext import ScrolledText
from services.audio_service import AudioService

class DialogueWindow:
    """
    Launches a new window, containing the dialogue.
    Starts the client on a separate thread. Recieves information from client to show the current
    state of the dialogue. Closes client upon closing the window.
    """
    _root: tk.Tk
    _chat_textbox: tk.Text
    _connect_button = tk.Button
    _response_var: StringVar
    _response_label: tk.Label
    _splashtext = ["Body of steel with a heart of gold", "He never misses!", "Your best chat buddy",
                   "Just Say \"Hi, Baxter!\"", "He can hear you", "More than three different emotions!",
                   "A very intelligent robot", "Likes conversations", "Don't ask him about politics",
                   "He's never sad!", "Knows lots of campfire stories", "Just like the Red Hood!"]

    def __init__(self, audio_service: AudioService, offline_mode: bool, ip: str, port: int,
                 connect_button=tk.Button):
        self._root = tk.Tk()
        self._root.title("Baxter: " + self._splashtext[random.randint(0, len(self._splashtext)-1)])
        self._connect_button = connect_button
        self._root.protocol("WM_DELETE_WINDOW", self._destroy)
        self._root.wm_resizable(width=False, height=False)

        chat_frame = tk.LabelFrame(self._root, text="Chat")
        chat_frame.pack(side="left")
        self._chat_textbox = ScrolledText(chat_frame, height=10, width=50, wrap=tk.WORD,
                                          state="disabled", autoseparators=True)
        self._chat_textbox.tag_config('baxter', foreground="blue")
        self._chat_textbox.tag_config('you', foreground="red")
        self._chat_textbox.grid(row=0, column=0)
        self._response_var = StringVar(chat_frame, value="Waking up Baxter, please wait...")
        self._response_label = tk.Label(chat_frame, textvariable=self._response_var)
        self._response_label.grid(row=1, column=0)

        chat_thread = threading.Thread(target=self._chat_threading,
                                             args=(audio_service, offline_mode, ip, port, ), daemon=True)
        chat_thread.start()
        self._root.mainloop()

    def set_response(self, response: str):
        """
        Shows a current state for the dialogue in the status bar.
        """
        self._response_label.configure(foreground="black")
        self._response_var.set(response)

    def raise_error(self, error_message):
        """
        Shows an error message in the status bar.
        """
        self._response_label.configure(foreground="red")
        self._response_var.set(error_message)

    def add_dialogue_line(self, line: str):
        """
        Shows dialogue int whe window.
        """
        self._chat_textbox.configure(state="normal")
        if "[You]" in line:
            self._chat_textbox.insert(tk.END, line + '\n', 'you')
        else:
            self._chat_textbox.insert(tk.END, line.replace(' \' ', '') + '\n', 'baxter')
        self._chat_textbox.configure(state="disabled")
        self._chat_textbox.see(tk.END)

    @staticmethod
    def is_active():
        return True

    def _chat_threading(self, audio_service: AudioService, offline_mode: bool, ip: str, port: int):
        """
        Launches the client.
        """
        from services.main_chat_service import MainService
        main_serv = MainService(audio_service=audio_service, offline_mode=offline_mode, output_win=self)
        main_serv.connect(ip, port)
        main_serv.run_async()

    def _destroy(self):
        try:
            self._connect_button.configure(state="normal", text="Connect")
        except:
            pass

        self._root.destroy()