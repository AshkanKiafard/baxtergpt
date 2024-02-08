#!/usr/bin/python3

import baxter_brain as bbrain
import baxter_ear as bear
import baxter_mouth as bmouth
from audio_service import AudioService

def main():
    input_file_path = 'input/prompt_audio.wav'
    output_file_path = 'output/baxter_audio'

    context = None

    while True:
        # record request with audio_service
        audio_serv = AudioService(recording_method="auto")
        audio_serv.set_output_path(input_file_path)
        audio_serv.set_recording_device(1)
        audio_serv.record()
        audio_serv.save_recording()

        # convert audio to text with bear
        req_text = bear.audio_to_text(input_file_path)
        if req_text != "":
            print("Human:", req_text)

            # give the text to bbrain and get a response wit emotion
            answer, emotion, context = bbrain.get_respond(req_text, context)
            print("[Baxter emotion]: ", emotion)
            print("Baxter: ", answer)

            # generate audio file from response with bmouth
            bmouth.save_text_to_speech(answer, output_file_path)

            # play audio file with audio_service
            print("Baxter is speaking ...")
            audio_serv.play(output_file_path + ".wav")

if __name__ == "__main__":
    main()