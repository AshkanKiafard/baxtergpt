#!/usr/bin/python3

from src.services import response_service as rep_serv
from src.services import text_to_audio_service as tta_serv
from src.services import audio_to_text_service as att_serv
from src.services.audio_service import AudioService
from src.rasa.input_classifier import InputClassifier
import asyncio, socket

HOST = "141.51.131.141"
PORT = 65432

async def main():
    input_file_path = '../resources/audio/input/prompt_audio.wav'
    output_file_path = '../resources/audio/output/baxter_audio.wav'

    classifier = InputClassifier()
    context = None
    previous_answer = None
    previous_command = None

    # initializing the audio service
    audio_serv = AudioService(recording_method="auto")
    audio_serv.set_output_path(input_file_path)
    audio_serv.set_recording_device(1)

    should_end = False
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        while True:
            if not previous_command:
                answer = "Hi I am Baxter! I'm glad to see some friendly faces! What is your name?"
                emotion = "greeting"
                command = "greeting"
            else:
                audio_serv.record()
                audio_serv.save_recording()

                # convert audio to text with att_serv
                user_input = att_serv.audio_to_text(input_file_path)

                if not user_input:
                    answer = "Sorry, I did not understand that, can you please repeat?"
                    emotion = "confused"

                print("Human:", user_input)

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

            s.sendall(bytes(emotion, 'utf-8'))

            # generate audio file from response with tta_serv
            tta_serv.save_text_to_speech(answer, output_file_path)

            print(f"Baxter [{emotion}]: {answer}")

            # play audio file with audio_service
            audio_serv.play(output_file_path)

            # engine.say(answer)

            previous_answer = answer.replace("Okay, repeating! ", "").strip()
            previous_command = command

            if should_end:
                break

if __name__ == "__main__":
    asyncio.run(main())