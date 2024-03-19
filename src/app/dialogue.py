import random
import tkinter as tk
import tkinter.font as tkFont
from tkinter import StringVar
from tkinter.scrolledtext import ScrolledText

class DialogueWindow:
    _root: tk.Tk
    _chat_textbox: tk.Text
    _response_var: StringVar
    _response_label: tk.Label
    _splashtext = ["Body of steel with a heart of gold", "He never misses!", "Your best chat buddy",
                   "Just Say \"Hi, Baxter!\"", "He can hear you", "More than three different emotions!",
                   "A very intelligent robot", "Likes conversations", "Don't ask him about politics",
                   "He's never sad!", "Knows lots of campfire stories", "Just like the Red Hood!"]

    def __init__(self, onclose_func):
        self._root = tk.Tk()
        self._root.title("Baxter: " + self._splashtext[random.randint(0, len(self._splashtext))])
        self._root.protocol("WM_DELETE_WINDOW", onclose_func)
        self._root.wm_resizable(width=False, height=False)

        chat_frame = tk.LabelFrame(self._root, text="Chat", font=("Sergoe UI", 12))
        chat_frame.pack(side="left")
        self._chat_textbox = ScrolledText(chat_frame, height=10, width=50, wrap=tk.WORD, state="disabled", autoseparators=True,
                                          font=("Sergoe UI", 10))
        self._chat_textbox.tag_config('baxter', foreground="blue")
        self._chat_textbox.tag_config('you', foreground="red")
        self._chat_textbox.grid(row=0, column=0)
        self._response_var = StringVar(chat_frame, value="Waking up Baxter, please wait...")
        self._response_label = tk.Label(chat_frame, textvariable=self._response_var, font=("Sergoe UI", 12))
        self._response_label.grid(row=1, column=0)
    def mainloop(self):
        self._root.mainloop()

    def set_response(self, response: str):
        self._response_label.configure(foreground="black")
        self._response_var.set(response)

    def raise_error(self, error_message):
        self._response_label.configure(foreground="red")
        self._response_var.set(error_message)

    def add_dialogue_line(self, line: str):
        self._chat_textbox.configure(state="normal")
        if "[You]" in line:
            self._chat_textbox.insert(tk.END, line + '\n', 'you')
        else:
            self._chat_textbox.insert(tk.END, line.replace(' \' ', '') + '\n', 'baxter')
        self._chat_textbox.configure(state="disabled")
        self._chat_textbox.see(tk.END)

    def destroy(self):
        self._root.destroy()