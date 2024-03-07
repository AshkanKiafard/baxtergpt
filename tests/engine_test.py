#!/usr/bin/python3

from responsive_voice import ResponsiveVoice
engine = ResponsiveVoice(gender=ResponsiveVoice.MALE, rate=0.5)
engine.say("Hi!")
