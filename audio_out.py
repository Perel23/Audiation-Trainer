import numpy as np
import sounddevice as sd

from constants import SAMPLE_RATE


class Drone:
    def __init__(self):
        self._stream = None
        self._phase = 0.0

    @property
    def playing(self):
        return self._stream is not None and self._stream.active

    def start(self, freq):
        self.stop()
        self._phase = 0.0

        def callback(outdata, frames, time_info, status):
            t = (self._phase + np.arange(frames)) / SAMPLE_RATE
            self._phase += frames
            signal = 0.7 * np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 2 * t)
            signal *= 0.3
            outdata[:, 0] = signal.astype(np.float32)

        self._stream = sd.OutputStream(
            samplerate=SAMPLE_RATE, channels=1, dtype="float32",
            callback=callback, blocksize=2048,
        )
        self._stream.start()

    def stop(self):
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None