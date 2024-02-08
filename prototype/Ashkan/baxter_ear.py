#!/usr/bin/python3

# transcribes audio to text and asks Baxter for a response

import whisper
model = whisper.load_model("base.en")

def audio_to_text(file_path):
    """
    Transcribes audio file in path to text and returns it
    Parameters:
        file_path: string
    """
    if file_path.endswith(".mp3") or file_path.endswith(".wav"):
        result = model.transcribe(file_path)
        text = result["text"]
        return text
    else:
        return None


