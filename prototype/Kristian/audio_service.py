#!/usr/bin/python3

from pvrecorder import PvRecorder
from time import sleep
import simpleaudio as sa
import wave, struct, threading

class AudioService:
    """
    Main class that is used to record audio lines via set recording device, save recording to a .wav files and play them through the speakers.
    Please ensure that the correct recording device is set before you begin the recording process!

    Usage example:
        from audio_service import AudioService
        from time import sleep

        aserv = AudioService()
        aserv.set_recording_device(3)

        # Record an audio line and save it
        aserv.record()
        sleep(4)
        aserv.stop_recording()

        # Play the audio file
        aserv.play_file()


    Methods:
        show_recording_devices() - prints an array of all available recording devices to terminal.
        set_recording_device(index: int) - sets the recording device from the devices array.
        set_output_path(path: str) - sets the record path for audio output.

        record() - begins the recording process.
        stop_recording() - stops the recording process.
        stop_recording_with_user_input() - stops the recording process when user presses Enter.

        set_automatic_save() - sets whether the audio should be automatically saved after recording is finished.
        save_recording() - saves previously recorded audio into a new .wav audio file.

        play_file(path: str) - Plays an audio file in the .wav format from the given path.
    """
    _CHANNELS: int = 2
    _FRAME_LENGTH: int = 512

    _device_index: int = 0
    _path: str = "output.wav"
    _frames: list = []
    _is_recording: bool = True
    _automatic_save: bool = True

    @staticmethod
    def show_recording_devices():
        """
        Prints an array of all available recording devices to terminal.
        Use this method to set up the correct recording device before you begin recording!
        """
        devices = PvRecorder.get_available_devices()
        print(devices)

    @staticmethod
    def play_file(path: str = _path):
        """
        Used for playing audio files in the .wav format.
        If path is not declared, the last saved audio file will be used instead.

        Parameters:
            path: str (default: _path) - path to the audio file.
        """
        wav = sa.WaveObject.from_wave_file(path)
        play = wav.play()
        play.wait_done()

    def set_recording_device(self, index: int):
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
        recorder = PvRecorder(self._FRAME_LENGTH, self._device_index)
        recorder.start()

        self._frames = []
        print("\nRecording...")
        while self._is_recording:
            self._frames += recorder.read()

        print("Recording finished")
        recorder.stop()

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
        sleep(0.5)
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
        sleep(0.5)
        input("Press Enter to stop recording")
        self.stop_recording()

    def stop_recording(self):
        """
        Stops the recording process.
        Calls the save_recording() method to save recorded audio into a file if automatic save is enabled.
        Call the set_automatic_save() method to change the automated saving setting.
        """
        self._is_recording = False
        if self._automatic_save: self.save_recording()

    def record(self):
        """
        Begins the recording process.
        Call the stop_recording() or await_user_input_stop() to stop recording.
        """
        self._is_recording = True

        recording_thread = threading.Thread(target=self._record_threading, daemon=True)
        recording_thread.start()


if __name__ == "__main__":
    aserv = AudioService()
    aserv.set_recording_device(3)

    # Record an audio line and save it
    aserv.record()
    sleep(4)
    aserv.stop_recording()

    # Play the audio file
    aserv.play_file()