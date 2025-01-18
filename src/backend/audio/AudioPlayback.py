import threading
from pydub import AudioSegment
from pydub.playback import play
import io
import wave
import base64
import time

class AudioPlayback:
    def __init__(self):
        """
        Initializes the AudioPlayback class. Prepares for threaded audio playback.
        """
        self.playback_thread = None
        self.stop_flag = threading.Event()

    def play(self, base64_audio: str, sample_rate=44100, channels=1, sample_width=2):
        """
        Plays audio data from a base64 encoded WAV string in a separate thread.
        :param base64_audio: Base64 encoded WAV audio data.
        :param sample_rate: Sample rate of the audio (default: 44100)
        :param channels: Number of audio channels (default: 1)
        :param sample_width: Sample width in bytes (default: 2 for 16-bit audio)
        """
        if not base64_audio:
            print("No audio data to play.")
            return

        if self.playback_thread and self.playback_thread.is_alive():
            self.stop()

        def playback():
            try:
                # Decode base64 string to bytes
                wav_data = base64.b64decode(base64_audio)

                # Create a BytesIO object from the decoded data
                wav_buffer = io.BytesIO(wav_data)

                # Create AudioSegment from WAV data
                audio_segment = AudioSegment.from_wav(wav_buffer)

                # Play the audio
                play(audio_segment)
            except Exception as e:
                print(f"Error playing audio: {e}")
            finally:
                self.stop_flag.clear()

        # Reset and start the playback thread
        self.stop_flag.clear()
        self.playback_thread = threading.Thread(target=playback, daemon=True)
        self.playback_thread.start()

    def stop(self):
        """
        Stops audio playback if a thread is currently running.
        """
        if self.playback_thread and self.playback_thread.is_alive():
            self.stop_flag.set()
            # No need to join, the thread will exit when it sees the stop flag

    def is_playing(self):
        """
        Checks if an audio playback thread is active.
        :return: True if a playback thread is active, False otherwise.
        """
        return self.playback_thread.is_alive() if self.playback_thread else False