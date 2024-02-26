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

    while True:
        # record request with audio_service
        audio_serv = AudioService(recording_method="auto")
        audio_serv.set_output_path(input_file_path)
        audio_serv.set_recording_device(1)
        audio_serv.record()
        audio_serv.save_recording()

        # convert audio to text with bear
        req_text = bear.audio_to_text(input_file_path)

        if not req_text:
            answer = "Sorry, i did not understand that, can you please repeat!"
            emotion = "confused"
        
        print("Human:", req_text)

        command = await classifier.classify(req_text)

        if command == "stop":
            # todo play good bye gestures
            audio_serv.stop_recording()
            answer = "Okay, i will end the conversation. If you have any further assistance in the future, feel free to return. Have a great day!"
            emotion = "sad"
            print("Baxter: ", answer)
            bmouth.save_text_to_speech(answer, output_file_path)
            audio_serv.play(output_file_path + ".wav")
            break
        elif command == "greet":
            # play greeting gestures
            answer = "hello, my name is baxter. How can i help you?"
            emotion = "habby"
            
        elif command == "pause":
            # todo interrupt the output
            answer = "Okay, i am waiting. Let me know if you want to continue the conversation."
            emotion = "habby"
            # stay in this loop as long as the command is not resuming or greeting
            while True:
                audio_serv.record()
                audio_serv.save_recording()
                req_text = bear.audio_to_text(input_file_path)
                command = await classifier.classify(req_text)
                if command == "resume" or command == "greet":
                    break
            
        elif command == "repeat":
            if not previous_answer:
                answer = "We just started our conversation. What should i repeat!"
            else:
                answer = "Okay repeating. " + previous_answer
            emotion = "confused"
            
        elif command == "request" or command == "resume":
            # give the text to bbrain and get a response wit emotion
            answer, emotion, context = bbrain.get_respond(req_text, context)
       
        print("[Baxter emotion]: ", emotion)
        print("Baxter: ", answer)
            
        previous_answer = answer

        # generate audio file from response with bmouth
        bmouth.save_text_to_speech(answer, output_file_path)

        # play audio file with audio_service
        print("Baxter is speaking ...")
        audio_serv.play(output_file_path + ".wav")

if __name__ == "__main__":
    asyncio.run(main())