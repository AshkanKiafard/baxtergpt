#!/usr/bin/python3

import baxter_brain as bbrain
import baxter_ear as bear
from audio_service import AudioService
from input_classifier import InputClassifier
import asyncio
from responsive_voice import ResponsiveVoice


async def main():
    input_file_path = '../resources/input/prompt_audio.wav'

    classifier = InputClassifier()
    context = None
    previous_answer = None
    previous_command = None

    # initializing the audio service
    audio_serv = AudioService(recording_method="auto")
    audio_serv.set_output_path(input_file_path)
    audio_serv.set_recording_device(0)

    # initializing the text-to-speech engine
    engine = ResponsiveVoice(gender=ResponsiveVoice.MALE, rate=0.5)

    while True:
        audio_serv.record()
        audio_serv.save_recording()

        # convert audio to text with bear
        user_input = bear.audio_to_text(input_file_path)

        if not user_input:
            answer = "Sorry, i did not understand that, can you please repeat!"
            emotion = "confused"

            print(f"Baxter [{emotion}]: {answer}")

            engine.say(answer)
            continue
        
        print("Human:", user_input)

        command = await classifier.classify(user_input)

        if not previous_command:
            answer, emotion, context = bbrain.get_respond("say greeting message, " + user_input, context)

        elif command == "stop":
            # todo play good bye gestures
            audio_serv.stop_recording()

            answer = "Goodbye! If you ever need assistance or just want to chat again, feel free to reach out."
            emotion = "sad"

            print(f"Baxter [{emotion}]: {answer}")
            
            engine.say(answer)
            break
            
            
        elif command == "repeat":
            answer = previous_answer
            emotion = "confused"

            print(f"Baxter [{emotion}]: Okay, repeating! {answer}")
            
            engine.say("Okay, repeating! " + answer)
            continue


        else: # command == "out_of_scope"
            answer, emotion, context = bbrain.get_respond(user_input, context)

       
        print(f"Baxter [{emotion}]: {answer}")
            
        previous_answer = answer
        previous_command = command


        engine.say(answer)

if __name__ == "__main__":
    asyncio.run(main())