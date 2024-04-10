from gtts import gTTS
from pydub import AudioSegment
import json

with open("../resources/data/settings.json") as file:
    data = json.load(file)["model"]

def save_text_to_speech(text, path):
    """
    converts texts to audio file and saves it in the given path
    """
    tts = gTTS(text, lang=data["lang"], tld=data["accent"])
    tts.save(path + ".mp3")
    sound = AudioSegment.from_mp3(path + ".mp3")
    sound.export(path + ".wav", format="wav")