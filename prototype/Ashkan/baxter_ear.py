#!/usr/bin/python3

# transcribes audio to text and asks Baxter for a response

import os
import whisper
import baxter_brain as bb

model = whisper.load_model("base.en")

def main():
    """
   transcribes audio files in audio/ and asks Baxter
   Default function when running this script
    """
    for file in os.listdir("audio/"):
        if file.endswith(".mp3"):
            question = audio_to_text(f"audio/{file}")
            print("Question:" + question)
            bb.stream_respond(question)

def audio_to_text(file_path):
    """
    file_path: string
    Transcribes audio_file to text and returns it
    """
    if file_path.endswith(".mp3"):
        result = model.transcribe(file_path)
        text = result["text"]
        return text
    else:
        return None

if __name__ == "__main__":
    main()


