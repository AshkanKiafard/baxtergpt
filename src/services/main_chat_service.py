
from src.services import response_service as rep_serv
from src.services import text_to_audio_service as tta_serv
from src.services import audio_to_text_service as att_serv
from src.services.audio_service import AudioService
from src.services.input_classifier import InputClassifier
import asyncio, socket, json

class MainService:
    _connection_socket: socket
    _audio_service: AudioService
    _offline_mode: bool

    _input_file_path = '../../resources/input/prompt_audio.wav'
    _output_file_path = '../../resources/output/baxter_audio'

    def __init__(self, audio_service: AudioService, offline_mode: bool = False):
        self._offline_mode = offline_mode
        self._audio_service = audio_service
        self._audio_service.set_output_path(self._input_file_path)

    def connect(self, host, port):
        if not self._offline_mode:
            self._connection_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self._connection_socket.connect((host, port))

    async def _main(self):
        classifier = InputClassifier()
        context = None
        previous_answer = None
        previous_command = None
        message = None

        should_end = False

        # Un-tuck Baxter
        if not self._offline_mode:
            message = json.dumps({"emotion": None, "command": "start", "audio_duration": None})
            self._connection_socket.sendall(bytes(message, 'utf-8'))

        while True:
            if not previous_command:
                answer = "Hi I am Baxter! I'm glad to see some friendly faces! What is your name?"
                emotion = "greeting"
                command = "out_of_scope"
            else:
                self._audio_service.record()
                self._audio_service.save_recording()

                # Convert audio to text with att_serv
                user_input = att_serv.audio_to_text(self._input_file_path)

                if not user_input or len(user_input) < 3:
                    answer = "Sorry, I did not understand that, can you please repeat?"
                    emotion = "confused"
                    command = "out_of_scope"
                    print("Human:", user_input)

                else:
                    print("Human:", user_input)
                    # Get a command from rasa
                    command = await classifier.classify(user_input)

                    if command == "stop":
                        self._audio_service.stop_recording()

                        answer = "Goodbye! If you ever need assistance or just want to chat again, feel free to reach out."
                        emotion = "sad"
                        should_end = True

                    elif command == "repeat":
                        answer = "Okay, repeating! " + previous_answer
                        emotion = "confused"

                    # command == "out_of_scope"
                    else:
                        answer, emotion, context = rep_serv.get_respond(user_input, context)

            # generate audio file from response with tta_serv
            tta_serv.save_text_to_speech(answer, self._output_file_path)

            print(f"Baxter [{emotion}]: {answer}")

            if not self._offline_mode:
                duration = self._audio_service.get_duration(self._output_file_path + ".wav")
                message = {"emotion": emotion, "command": command, "audio_duration": duration}
                message = json.dumps(message)
                self._connection_socket.sendall(bytes(message, 'utf-8'))

            # play audio file with audio_service
            self._audio_service.play(self._output_file_path + ".wav")

            previous_answer = answer.replace("Okay, repeating! ", "").strip()
            previous_command = command

            if should_end:
                break

    def run_async(self):
        asyncio.run(self._main())

if __name__ == "__main__":
    auds = AudioService(recording_method="auto")
    auds.set_recording_device(1)
    ms = MainService(audio_service=auds, offline_mode=True)
    ms.run_async()