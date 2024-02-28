#!/usr/bin/python3

import baxter_brain as bbrain
import baxter_ear as bear
import baxter_mouth as bmouth
from audio_service import AudioService
from input_classifier import InputClassifier
import asyncio

async def main():
    input_file_path = '../resources/input/prompt_audio.wav'
    output_file_path = '../resources/output/baxter_audio'

    classifier = InputClassifier()
    context = None
    previous_answer = None
    previous_command = None

    # initializing the audio service
    audio_serv = AudioService(recording_method="auto")
    audio_serv.set_output_path(input_file_path)
    audio_serv.set_recording_device(0)

    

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
            #bmouth.save_text_to_speech(answer, output_file_path)
            #audio_serv.play(output_file_path + ".wav")
            break
            
        elif command == "pause":
            # todo interrupt each process
            answer = "Okay, i am waiting. Let me know if you want to continue the conversation."
            emotion = "habby"
            audio_serv.stop_playing()
            
            #bmouth.save_text_to_speech(answer, output_file_path)
            #audio_serv.play(output_file_path + ".wav")
            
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

        # generate audio file from response with bmouth
        #bmouth.save_text_to_speech(answer, output_file_path)

        # play audio file with audio_service
        #print("Baxter is speaking ...")
        #audio_serv.play(output_file_path + ".wav")

if __name__ == "__main__":
    asyncio.run(main())