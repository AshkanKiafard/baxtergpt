#!/usr/bin/python3

from gtts import gTTS
from pydub import AudioSegment

def save_text_to_speech(text, path):
    tts = gTTS(text, lang="en")
    tts.save(path + ".mp3")
    sound = AudioSegment.from_mp3(path + ".mp3")
    sound.export(path + ".wav", format="wav")