from services import response_service as rep_serv, text_to_audio_service as tta_serv, audio_to_text_service as att_serv
from services.audio_service import AudioService
from services.input_classifier import InputClassifier
from app.ui_chat_window import DialogueWindow
import asyncio, socket, json, warnings, random
import datetime


class MainService:
    """
    Class for chatting with baxter, connecting with server and sending relevant data to server (and UI app)
    """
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
        # offline mode: for testing purposes. You can chat with ollama but you will not be connected to server
        self._offline_mode = offline_mode
        self._output_win = output_win
        # service for recording voice and playing audio
        self._audio_service = audio_service
        # set the path, where voice recordings should be saved (and retrieved by whisper for TTS)
        self._audio_service.set_output_path(self._input_file_path)
        with open(self._prescribed_file_path) as file:
            self._prescribed = json.load(file)

    def connect(self, host, port):
        if not self._offline_mode:
            # connect to server, if offline mode is off
            self._send_response_to_app(True, f"Connecting to {host}:{port}. Please wait...")
            self._connection_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            try:
                self._connection_socket.connect((host, port))
            except Exception as e:
                self._send_response_to_app(False, "Connection failed. Please restart!")

            self._send_response_to_app(True, "Connection successful!")

    async def _mainloop(self):
        # rasa classifier for detecting certain commands in user input (what users says in microphone)
        classifier = InputClassifier()
        # context (history) for ollama, in order it remembers conversations
        context = None
        command = None
        entities_dict = {}
        # image recieved from server, so lava can describe it
        image_data = b""
        # save previous variables for some certain cases, for example when ollama has to repeat itself (when command=="repeat")
        previous_answer = None
        last_emotion = ""
        previous_command = None
        # predefined greeting/goodbye lines that play randomly each time this class is initialized
        greeting_lines = self._prescribed["greeting"]
        exit_lines = self._prescribed["exit"]
        # if conversation should end, for example when users says goodbye! (when command=="stop")
        self._should_end = False
        # if user asks Baxter to describe its surroundings, server should capture a photo from head_camera and send it to client
        self._should_receive_image = False

        # main logic of conversation. While breaks, when command "stop" is detected in user input, for example when users says goodbye!
        while True:
            if self._should_end:
                if not self._offline_mode:
                    self._send_to_server(face="sleep")

                    self._connection_socket.close()
                self._send_response_to_app(False, "Dialogue finished. Please restart!")
                break

            # very first thing Baxter says
            if not previous_command:
                answer = greeting_lines[random.randint(0, len(greeting_lines)-1)]
                emotion = "greeting"
                command = "greeting"

            elif not self._offline_mode and self._should_receive_image:
                # Receive the image from server
                self._send_to_server(face="image")
                self._send_response_to_app(True, "Baxter is analyzing the image...")
                while True:
                    chunk = self._connection_socket.recv(4096)
                    # "end" signals end of data chunk of image sent by server to client
                    if 'end' in str(chunk):
                        image_data += chunk[:-3]
                        break
                    else:
                        image_data += chunk
                answer = rep_serv.describe_the_image(bytes_image=image_data)
                emotion = "happy"
                self._should_receive_image = False
                self._send_to_server(face="happy")

            else:
                self._send_to_server(face="hear")
                self._send_response_to_app(True, "Recording your voice...")
                # waits until user starts speaking and records/saves it as audio file
                self._audio_service.record()
                self._audio_service.save_recording()

                # Convert audio to text with att_serv (whisper)
                self._send_to_server(face="wait")
                self._send_response_to_app(True, "Translating your speech...")
                user_input = att_serv.audio_to_text(self._input_file_path)

                # user input too short or not valid
                if not user_input or len(user_input) < 2:
                    answer = "Sorry, I did not understand that, can you please repeat?"
                    emotion = "confused"
                    command = "out_of_scope"
                    self._send_line_to_app("[You]" + user_input)

                else:
                    self._send_line_to_app("[You]" + user_input)

                    # Get a command from rasa
                    self._send_response_to_app(True, "Classifying a command...")
                    command, entities_dict = await classifier.classify(user_input)

                    # marks the end of the conversatiion
                    if command == "stop":
                        self._audio_service.stop_recording()
                        answer = exit_lines[random.randint(0, len(exit_lines)-1)]
                        emotion = "goodbye"
                        self._should_end = True

                    elif command == "repeat":
                        answer = "Okay, repeating! " + previous_answer
                        emotion = last_emotion

                    elif command == "date":
                        current_date = datetime.date.today().strftime("%A, %B %d, %Y")
                        answer = "Today is " + current_date
                        emotion = "neutral"

                    elif command == "time":
                        current_time = datetime.datetime.now().time().strftime("%H:%M")
                        answer = "Current time in Kassel is " + current_time
                        emotion = "neutral"

                    elif command == "high_five":
                        answer = "Haiiiiiii Faaaaaaaaaaaaaaaive"
                        emotion = "highfive"

                    elif command == "start_game":
                        answer = "Okay, let's play rock paper scissors... rock, paper, scissors... What is your choice?"
                        emotion = "happy"

                    elif command == "choose_option" and previous_command == "start_game":
                        choices = ["rock", "paper", "scissors"]
                        baxter_choice = random.choice(choices)
                        user_choice = None
                        if "choice" in entities_dict:
                            user_choice = entities_dict["choice"]

                        if user_choice:
                            answer, emotion = decide_winner(baxter_choice, user_choice)
                          
                        else:
                            answer = f"Sorry, i did not understand your choice, so i can not decide who is the winner, but i can tell you that i chose {baxter_choice}."
                            emotion = "confused"

                    elif command == "analyze_image":
                        answer = "Okay, let me have a look!"
                        emotion = "looking"
                        # server should send an captured image to client so lava can describe it
                        self._should_receive_image = True

                    else:
                        self._send_to_server(face="think")
                        self._send_response_to_app(True, "Getting a response from Baxter...")
                        answer, emotion, context = rep_serv.get_respond(user_input, context)

            # Generate audio file from response with tta_serv (GTTS)
            self._send_response_to_app(True, "Creating Baxter's voice line...")
            tta_serv.save_text_to_speech(answer, self._output_file_path)

            self._send_line_to_app(f"[Baxter] ({emotion}) ({command.replace('_', ' ')}) {answer}")
            
            # audio duration is sent to server ínorder to synchronize baxter arm movement with the answer
            duration = self._audio_service.get_duration(self._output_file_path + ".wav")
            self._send_to_server(emotion=emotion, command=command, duration=duration, face=emotion)

            # Play audio file with audio_service
            self._send_response_to_app(True, "Playing Baxter's answer...")
            self._audio_service.play(self._output_file_path + ".wav")

            previous_answer = answer.replace("Okay, repeating! ", "").strip()
            last_emotion = emotion
            previous_command = command

    def _send_response_to_app(self, resp_type: bool, line: str):
        try:
            self._output_win.set_response(line) if resp_type else self._output_win.raise_error(line)
        except:
            self._should_end = True

    def _send_line_to_app(self, line: str):
        """
        send a string to UI App, that is shown at the bottom of UI App
        """
        try:
            self._output_win.add_dialogue_line(line)
        except:
            self._should_end = True

    def _send_to_server(self, emotion=None, command=None, face=None, duration=0):
        """
        if connected to server, this methods send relevant information such as emotion (for arm animation), audio duration (for synchronization), command and face emotion (for screen) to server
        """
        if not self._offline_mode:
            self._connection_socket.sendall(bytes(
                json.dumps({"emotion": emotion, "command": command, "audio_duration": duration, "face": face}), 'utf-8'))

    def run_async(self):
        asyncio.run(self._mainloop())



def decide_winner(baxter_choice, user_choice):
    """
    decide who is the winner in rock-paper-scissors game and return a message and emotion

    :param baxter_choice: baxter choice [rock, paper, scissors]
    :param user_choice: user choice [rock, paper, scissors]
    """
    # All possible choices
    outcomes = {
        ('rock', 'scissors'): ('I chose rock... I win! Rock beats scissors.', "happy"),
        ('scissors', 'paper'): ('I chose scissors... I win! Scissors beats paper.', "happy"),
        ('paper', 'rock'): ('I chose paper... I win! Paper beats rock.', "happy"),

        ('scissors', 'rock'): ('I chose scissors... You win! Rock beats scissors.', "sad"),
        ('paper', 'scissors'): ('I chose paper...You win! Scissors beats paper.', "sad"),
        ('rock', 'paper'): ('I chose rock... You win! Paper beats rock.', "sad"),
        
        ('rock', 'rock'): ("I chose rock... It's a tie! We both chose rock.", "neutral"),
        ('paper', 'paper'): ("I chose paper... It's a tie!  We both chose paper.", "neutral"),
        ('scissors', 'scissors'): ("I chose scissors... It's a tie! We both chose scissors.", "neutral")
    }
    
    return outcomes[(baxter_choice, user_choice)]
  