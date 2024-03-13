
from services import response_service as rep_serv
from services import text_to_audio_service as tta_serv
from services import audio_to_text_service as att_serv
from services.audio_service import AudioService
from services.input_classifier import InputClassifier
import asyncio, socket, json

HOST = "141.51.131.147"
PORT = 65432

async def main():
    input_file_path = '../resources/audio/input/prompt_audio.wav'
    output_file_path = '../resources/audio/output/baxter_audio.wav'

    classifier = InputClassifier()
    context = None
    previous_answer = None
    previous_command = None
    message = None

    # initializing the audio service
    audio_serv = AudioService(recording_method="auto")
    audio_serv.set_output_path(input_file_path)
    audio_serv.set_recording_device(1)

    should_end = False
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        # untuck baxter
        message = json.dumps({"emotion": None, "command": "start", "audio_duration": None})
        s.sendall(bytes(message, 'utf-8'))

        while True:
            if not previous_command:
                answer = "Hi I am Baxter! I'm glad to see some friendly faces! What is your name?"
                emotion = "greeting"
                command = "out_of_scope"
            else:
                audio_serv.record()
                audio_serv.save_recording()

                # convert audio to text with att_serv
                user_input = att_serv.audio_to_text(input_file_path)

                if not user_input or len(user_input) < 3:
                    answer = "Sorry, I did not understand that, can you please repeat?"
                    emotion = "confused"
                    command = "out_of_scope"
                    print("Human:", user_input)

                else:
                    print("Human:", user_input)
                    # get the command from rasa 
                    command = await classifier.classify(user_input)

                    if command == "stop":
                        audio_serv.stop_recording()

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
            tta_serv.save_text_to_speech(answer, output_file_path)

            print(f"Baxter [{emotion}]: {answer}")
            duration = audio_serv.get_duration(output_file_path)

            message = {"emotion": emotion, "command": command, "audio_duration": duration}
            message = json.dumps(message)
            s.sendall(bytes(message, 'utf-8'))

            # play audio file with audio_service
            audio_serv.play(output_file_path)

            previous_answer = answer.replace("Okay, repeating! ", "").strip()
            previous_command = command

            if should_end:
                break

if __name__ == "__main__":
    asyncio.run(main())