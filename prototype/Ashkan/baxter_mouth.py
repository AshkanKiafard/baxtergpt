#!/usr/bin/python3

from gtts import gTTS
def save_text_to_speech(text, path):
    tts = gTTS(text, lang="en")
    tts.save(path)