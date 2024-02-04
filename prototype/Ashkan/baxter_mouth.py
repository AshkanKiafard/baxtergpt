#!/usr/bin/python3

# Option 1
# RealtimeTTS

# from RealtimeTTS import TextToAudioStream, SystemEngine
#
# engine = SystemEngine()
# stream = TextToAudioStream(engine)
# stream.feed("Hello world! How are you today?")
# stream.play_async()

##############################################################################################################################################

# Option 2
# pyht

# from pyht import Client
# from pyht.client import TTSOptions
#
# client = Client(
#     user_id="Cmc5EoleSvcEwcEJzn89cKgjviE3",
#     api_key="a40130b289164f47bcdb2267a69decdf",
# )
# options = TTSOptions(voice="s3://voice-cloning-zero-shot/d9ff78ba-d016-47f6-b0ef-dd630f59414e/female-cs/manifest.json")
# for chunk in client.tts("Can you tell me your account email or, ah your phone number?", options):
#     # do something with the audio chunk
#     print(type(chunk))