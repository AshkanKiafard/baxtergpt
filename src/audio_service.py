#!/usr/bin/python3

from pvrecorder import PvRecorder
from time import sleep
import simpleaudio as sa
import wave, struct, threading
from pygame import mixer 

class AudioService:
    """
    Main class that is used to record audio lines via set recording device, save recording to a .wav files and play them through the speakers.

    There are two ways of recording: manual (by default) and automatic.
    The manual method allows you to begin recording and stop it at any place of the code with according methods.
    The automatic method will begin the recording and await from user to stop speaking for at least two seconds.

    Please ensure that the correct recording device is set before you begin the recording process!

    Methods:
        set_recording_method(recording_method: str) - sets the recording method to auto or manual.
        show_recording_devices() - prints an array of all available recording devices to terminal.
        set_recording_device(index: int) - sets the recording device from the devices array.
        set_output_path(path: str) - sets the record path for audio output.

        record(time: str) - begins the recording process.
        pause_recording() - pauses the recording.
        stop_recording() - stops the recording process.
        stop_recording_with_user_input() - stops the recording process when user presses Enter.

        set_automatic_save() - sets whether the audio should be automatically saved after recording is finished.
        save_recording() - saves previously recorded audio into a new .wav audio file.
        
        play(path: str) - Plays an audio file in the .wav format from the given path.
        stop_playing() - Used to interupt the playing
    """
    _CHANNELS: int = 2
    _FRAME_LENGTH: int = 512

    _device_index: int = 0
    _path: str = "output.wav"
    _frames: list = []
    _is_recording: bool = True
    _automatic_save: bool = True
    _recording_method: str
    _is_playing: bool = False

    def __init__(self, recording_method: str = "manual", automatic_saving: bool = True):
        self.set_recording_method(recording_method)
        self.set_automatic_save(automatic_saving)
        

    def set_recording_method(self, recording_method: str):
        """
        Sets the recording method to automatic or manual.
        Authomatic method will pause the program execution and record voice input until the user is silent.
        Manual method allows you to begin the recording and stop it at any moment with stop_recording().
        
        Parameters:
            recording_method: str - ether "auto" or "manual".
        """
        if recording_method == "manual" or recording_method == "auto":
            self._recording_method = recording_method

    @staticmethod
    def show_recording_devices():
        """
        Prints an array of all available recording devices to terminal.
        Use this method to set up the correct recording device before you begin recording!
        """
        devices = PvRecorder.get_available_devices()
        print(devices)

    def set_recording_device(self, index: int = 0):
        """
        Sets the recording device from the devices array, that can be seen using the show_recording_devices() method.

        Parameters:
            index: int - index of the device from the device array.
        """
        self._device_index = index

    def _record_threading(self):
        """
        Method used in record thread.
        """
        if self._recording_method == "auto":
            self._frames = []

        recorder = PvRecorder(self._FRAME_LENGTH, self._device_index)
        recorder.start()

        output = recorder.read()
        dots = ""
        dots_wait = 0
        if self._recording_method == "auto":
            print("\nAwaiting sound", end=" ")
            while len(list(filter(self._is_in_range, output))) < 100:
                output = recorder.read()

                if dots_wait == 15:
                    print("\rAwaiting sound" + dots, end=" ")
                    dots_wait = 0
                    dots += "."

                    if len(dots) == 4:
                        dots = ""
                dots_wait += 1


        print("\r◉ Recording", end="")
        silent: int = 0
        while self._is_recording and silent < 60:
            output = recorder.read()
            if self._recording_method == "auto" and len(list(filter(self._is_in_range, output))) < 100:
                silent += 1
            else:
                silent = 0

            self._frames += output

            if dots_wait == 15:
                print("\r◉ Recording" + dots, end=" ")
                dots_wait = 0
                dots += "."

                if len(dots) == 4:
                    dots = ""
            dots_wait += 1

        print("\r◼ Recording finished")
        recorder.stop()

    @staticmethod
    def _is_in_range(var: int) -> bool:
        return var > 100 or var < -100

    def _play_threading(self, path):
        """
        Method used in play thread.

        :param path: path to the wav file to play 
        """
        #print("Playing " + path)
        self._is_playing = True

        mixer.init()
        mixer.music.load(path)
        mixer.music.play()
        
        # Wait for audio playback to finish or until is_playing set to False 
        while mixer.music.get_busy() and self._is_playing:
            sleep(0.1)
        
        mixer.music.stop()
        mixer.music.unload()
        mixer.stop()

    def set_output_path(self, path: str):
        """
        Sets the record path for audio output.

        Parameters:
            path: str (default: "output.wav") - path for the audio file.
        """
        self._path = path

    def set_automatic_save(self, param: bool):
        """
        Sets whether the audio should be automatically saved after recording is finished.

        Parameters:
            param: bool - boolean parameter to decide, whether an automatic saving should be enabled.
        """
        self._automatic_save = param

    def save_recording(self):
        """
        Saves previously recorded audio into a new .wav audio file.
        """
        sleep(0.2)
        with wave.open(self._path, 'w') as wv:
            wv.setparams((1, 2, 16000, self._FRAME_LENGTH, "NONE", "NONE"))
            wv.writeframes(struct.pack("h" * len(self._frames), *self._frames))
            wv.close()
        print(f"Recording saved to \"{self._path}\"")

    def stop_recording_with_user_input(self):
        """
        Stops the recording process when user presses Enter.
        Calls the save_recording() method to save recorded audio into a file if automatic save is enabled.
        Call the set_automatic_save() method to change the automated saving setting.
        """
        sleep(0.2)
        input("Press Enter to stop recording")
        self.stop_recording()
        self._frames = []

    def pause_record(self):
        """
        Pauses the recording.
        To continue recording, use the record() method.
        """
        self._is_recording = False

    def stop_recording(self):
        """
        Stops the recording process.
        Calls the save_recording() method to save recorded audio into a file if automatic save is enabled.
        Call the set_automatic_save() method to change the automated saving setting.
        """
        self._is_recording = False
        if self._automatic_save: self.save_recording()
        self._frames = []

    def record(self, time: int = 0):
        """
        Begins the recording process.
        Call the stop_recording() or await_user_input_stop() to stop recording, or set the recording time in seconds
        to pause the recording afterward. The recording will be stopped, but not saved automatically!

        Parameters:
            time: int (default: 0) - sets the recording time in seconds.
        """
        self._is_recording = True

        recording_thread = threading.Thread(target=self._record_threading, daemon=True)
        recording_thread.start()

        if self._recording_method == "auto":
            recording_thread.join()
        elif time != 0:
            sleep(time)
            print("\rRecording paused")
            self.pause_record()

    def play(self, path: str = _path):
        """
        Used for playing audio files in the .wav format.
        If path is not declared, the last saved audio file will be used instead.

        Parameters:
            path: str (default: _path) - path to the audio file.
        """
        self._is_playing = False
        play_thread = threading.Thread(target=self._play_threading, args=(path,), daemon=True)
        play_thread.start()
        play_thread.join()  # do not wait for the thread 
        

    def stop_playing(self):
        """
        Used to interrupt the playing
        """
        self._is_playing = False
