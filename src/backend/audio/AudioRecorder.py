import pyaudio
import threading
import wave
import io
import base64

class AudioRecorder:
    """Manages Audio recording with threading support and outputs base64 encoded WAV."""

    def __init__(self, format=pyaudio.paInt16, channels=1, rate=8100, chunk=1024):
        self.isRecording = False
        self.format = format
        self.channels = channels
        self.rate = rate
        self.chunk = chunk
        self.frames = []
        self.audio_interface = pyaudio.PyAudio()
        self.stream = None
        self.thread = None
        self.lock = threading.Lock()  # To handle thread safety

    def is_recording(self) -> bool:
        """Returns True if audio is currently being recorded."""
        return self.isRecording

    def start_recording(self):
        """Starts audio recording in a separate thread."""
        if not self.isRecording:
            self.frames = []
            try:
                self.stream = self.audio_interface.open(format=self.format,
                                                        channels=self.channels,
                                                        rate=self.rate,
                                                        input=True,
                                                        frames_per_buffer=self.chunk)
            except Exception as e:
                print(f"Error opening audio stream: {e}")
                return
            self.isRecording = True
            print("Recording started...")
            # Start the recording thread
            self.thread = threading.Thread(target=self._record)
            self.thread.start()
        else:
            raise RuntimeError("Recording is already in progress.")

    def _record(self):
        """Records audio in a loop until stopped."""
        while self.isRecording:
            try:
                data = self.stream.read(self.chunk, exception_on_overflow=False)
                with self.lock:  # Ensure thread-safe access to frames
                    self.frames.append(data)
            except Exception as e:
                print(f"Error reading audio data: {e}")
                break

    def stop_recording(self) -> str:
        """Stops recording and returns audio data as base64 encoded WAV string."""
        if self.isRecording:
            self.isRecording = False
            if self.thread:
                self.thread.join()  # Wait for the recording thread to finish
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()

            with self.lock:  # Ensure thread-safe access to frames
                audio_data = b''.join(self.frames)

            # Convert to WAV format in memory
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, 'wb') as wav_file:
                wav_file.setnchannels(self.channels)
                wav_file.setsampwidth(self.audio_interface.get_sample_size(self.format))
                wav_file.setframerate(self.rate)
                wav_file.writeframes(audio_data)

            # Encode to base64
            wav_buffer.seek(0)
            base64_audio = base64.b64encode(wav_buffer.read()).decode('utf-8')

            print("Recording stopped. Returning base64 encoded audio data.")
            return base64_audio
        else:
            raise RuntimeError("No recording is in progress to stop.")

    def close(self):
        """Terminates the audio interface."""
        self.audio_interface.terminate()