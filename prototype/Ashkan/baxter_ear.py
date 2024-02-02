#!/usr/bin/python3

import os
import whisper
import baxter_brain as bb


model = whisper.load_model("base.en")

for file in os.listdir("audio/"):
    if file.endswith(".mp3"): 
        result = model.transcribe(f"audio/{file}")
        question = result["text"]
        print("Question:" + question)
        bb.respond(question)


