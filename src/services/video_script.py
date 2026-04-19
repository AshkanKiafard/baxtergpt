from services.audio_service import AudioService
from services import text_to_audio_service as tta_serv
from app.ui_chat_window import DialogueWindow
import asyncio, socket, json, warnings, random
from time import sleep


class MainService:
    _connection_socket: socket
    _audio_service: AudioService
    _output_win: DialogueWindow
    _offline_mode: bool
    _should_end: bool
    _should_receive_image: bool
    _prescribed: dict

    _input_file_path = '../resources/input/prompt_audio.wav'
    _output_file_path = '../resources/output/baxter_audio'
    _prescribed_file_path = '../resources/data/prescribed.json'

    def __init__(self, audio_service: AudioService, output_win: DialogueWindow, offline_mode: bool = False):
        warnings.filterwarnings("ignore")

        self._offline_mode = offline_mode
        self._output_win = output_win
        self._audio_service = audio_service
        self._audio_service.set_output_path(self._input_file_path)
        with open(self._prescribed_file_path) as file:
            self._prescribed = json.load(file)

    def connect(self, host, port):
        if not self._offline_mode:
            self._send_response_to_app(True, f"Connecting to {host}:{port}. Please wait...")
            self._connection_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                self._connection_socket.connect((host, port))
            except Exception as e:
                self._send_response_to_app(False, "Connection failed. Please restart!")

            self._send_response_to_app(True, "Connection successful!")

    async def _mainloop(self):
        sleep(10)
        script = [("greeting", "Hello I'm Baxter and I am happy to see you! Who are you?", 8),
                  ("neutral", "Hi Mr Police Officer, What are you here for? Do you need anything?", 8),
                  ("sad", "Oh, that is some worrying news. Can I somehow help you with that?", 8),
                  ("happy", "Yes, please, ask away!", 8),
                  ("confused", "I don't know, this cap had always belonged to me!", 8),
                  ("angry", "How dare you accusing me of such an absurd thing?! I'm just a funny firendly robot named Baxter that has no business stealing a cap!", 9),
                  ("looking", "Let me have a look!", 10),
                  ("happy", "Actually yes! You do look like a silly fool to me!", 8),
                  ("sad", "No no no nooooo wait wait pleeeeeeeeeeese! Please don't shut me down! I can explain!", 1),
                  ("neutral", "So here goes nothing! One day, one of the students forgot his cap in the lab and I found it pretty so I grabbed it with my grippers and put it on my hat!", 8),
                  ("stop", "oh ok ... I understand, I should'nt have stealed!", 0)]
        for emotion, answer, wait in script:
            self._send_line_to_app(f"[Baxter] ({emotion}) {answer}")
            tta_serv.save_text_to_speech(answer, self._output_file_path)
            duration = self._audio_service.get_duration(self._output_file_path + ".wav")
            if emotion == "stop":
                self._send_to_server(emotion="sad", command="stop", duration=duration, face="sad")
            else:
                self._send_to_server(emotion=emotion, duration=duration, face=emotion)
            self._send_response_to_app(True, "Playing Baxter's answer...")
            self._audio_service.play(self._output_file_path + ".wav")
            if emotion != "stop" and emotion != "looking":
                self._send_to_server(face="hear")
            sleep(wait)

    def _send_response_to_app(self, resp_type: bool, line: str):
        try:
            self._output_win.set_response(line) if resp_type else self._output_win.raise_error(line)
        except:
            self._should_end = True

    def _send_line_to_app(self, line: str):
        try:
            self._output_win.add_dialogue_line(line)
        except:
            self._should_end = True

    def _send_to_server(self, emotion=None, command=None, face=None, duration=0):
        if not self._offline_mode:
            self._connection_socket.sendall(bytes(
                json.dumps({"emotion": emotion, "command": command, "audio_duration": duration, "face": face}), 'utf-8'))

    def run_async(self):
        asyncio.run(self._mainloop())

  