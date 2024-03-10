#!/usr/bin/python3

import baxter_brain as bbrain
import baxter_ear as bear
import baxter_mouth as bmouth
from audio_service import AudioService
import socket
from time import sleep
HOST = "141.51.131.141"  # The server's hostname or IP address
PORT = 65432  # The port used by the server

def main():
    input_file_path = 'input/prompt_audio.wav'
    output_file_path = 'output/baxter_audio'

    context = None
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        while True:
            # record request with audio_service
            audio_serv = AudioService(recording_method="auto")
            audio_serv.set_output_path(input_file_path)
            audio_serv.set_recording_device(1)
            audio_serv.record()
            audio_serv.save_recording()

            # convert audio to text with att_serv
            req_text = bear.audio_to_text(input_file_path)
            if req_text != "":
                print("Human:", req_text)

                # give the text to rep_serv and get a response wit emotion
                answer, emotion, context = bbrain.get_respond(req_text, context)

                s.sendall(bytes(emotion, 'utf-8'))

                print("[Baxter emotion]: ", emotion)
                print("Baxter: ", answer)

                # generate audio file from response with tta_serv
                bmouth.save_text_to_speech(answer, output_file_path)

                # play audio file with audio_service
                print("Baxter is speaking ...")
                audio_serv.play(output_file_path + ".wav")



if __name__ == "__main__":
    main()