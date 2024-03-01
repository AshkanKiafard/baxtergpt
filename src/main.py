#!/usr/bin/python3

import baxter_brain as bbrain
import baxter_ear as bear
from audio_service import AudioService
from input_classifier import InputClassifier
import asyncio
from responsive_voice import ResponsiveVoice


async def main():
    input_file_path = '../resources/input/prompt_audio.wav'
    output_file_path = '../resources/output/baxter_audio.mp3'

    classifier = InputClassifier()
    context = None
    previous_answer = None
    previous_command = None

    # initializing the audio service
    audio_serv = AudioService(recording_method="auto")
    audio_serv.set_output_path(input_file_path)
    audio_serv.set_recording_device(0)

    engine = ResponsiveVoice(gender=ResponsiveVoice.MALE, rate=0.45)
    

    while True:
        audio_serv.record()
        audio_serv.save_recording()

        # convert audio to text with bear
        req_text = bear.audio_to_text(input_file_path)

        if not req_text:
            answer = "Sorry, i did not understand that, can you please repeat!"
            emotion = "confused"
        
        print("Human:", req_text)

        command = await classifier.classify(req_text)

        if previous_command == "pause":
            answer, emotion, context = bbrain.get_respond("i am back, " + req_text, context)

        elif not previous_command:
            answer, emotion, context = bbrain.get_respond("say hello message, " + req_text, context)

        elif command == "stop":
            # todo play good bye gestures
            audio_serv.stop_recording()
            audio_serv.stop_playing()
            answer, emotion, context = bbrain.get_respond("stop the conversation" , context)
            print("[Baxter emotion]: ", emotion)
            print("Baxter: ", answer)
            
            engine.get_mp3(answer, mp3_file=output_file_path)
            audio_serv.play(output_file_path)
            break
            
        elif command == "pause":
            # todo interrupt each process
            answer = "Okay, i am waiting. Let me know if you want to continue the conversation."
            emotion = "habby"
            audio_serv.stop_playing()
            
            engine.get_mp3(answer, mp3_file=output_file_path)
            audio_serv.play(output_file_path)
            
        elif command == "repeat":
            if not previous_answer:
                answer = "We just started our conversation. What should i repeat!"
            else:
                answer = "Okay repeating. " + previous_answer
            emotion = "confused"
            
        else: # command == "out_of_scope" or  command == "greet" or command == "resume":
            answer, emotion, context = bbrain.get_respond(req_text, context)

       
        print("[Baxter emotion]: ", emotion)
        print("Baxter: ", answer)
            
        previous_answer = answer
        previous_command = command


        engine.get_mp3(answer, mp3_file=output_file_path)
        audio_serv.play(output_file_path)

if __name__ == "__main__":
    asyncio.run(main())