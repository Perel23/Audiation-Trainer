import ctypes
import numpy as np
import sounddevice as sd

from constants import SAMPLE_RATE

# ---------------------------------------------------------------------------
# Load the Homebrew-installed aubio C library via ctypes
# ---------------------------------------------------------------------------
_lib = ctypes.CDLL("/opt/homebrew/lib/libaubio.dylib")


class _fvec_t(ctypes.Structure):
    _fields_ = [("length", ctypes.c_uint), ("data", ctypes.POINTER(ctypes.c_float))]


_lib.new_fvec.restype = ctypes.POINTER(_fvec_t)
_lib.new_fvec.argtypes = [ctypes.c_uint]
_lib.del_fvec.restype = None
_lib.del_fvec.argtypes = [ctypes.POINTER(_fvec_t)]

_lib.new_aubio_pitch.restype = ctypes.c_void_p
_lib.new_aubio_pitch.argtypes = [ctypes.c_char_p, ctypes.c_uint, ctypes.c_uint, ctypes.c_uint]
_lib.aubio_pitch_set_unit.restype = ctypes.c_uint
_lib.aubio_pitch_set_unit.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
_lib.aubio_pitch_set_tolerance.restype = ctypes.c_uint
_lib.aubio_pitch_set_tolerance.argtypes = [ctypes.c_void_p, ctypes.c_float]
_lib.aubio_pitch_do.restype = None
_lib.aubio_pitch_do.argtypes = [ctypes.c_void_p, ctypes.POINTER(_fvec_t), ctypes.POINTER(_fvec_t)]
_lib.aubio_pitch_get_confidence.restype = ctypes.c_float
_lib.aubio_pitch_get_confidence.argtypes = [ctypes.c_void_p]
_lib.del_aubio_pitch.restype = None
_lib.del_aubio_pitch.argtypes = [ctypes.c_void_p]

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
BUFFER_SIZE = 2048
HOP_SIZE = BUFFER_SIZE // 2

CONFIDENCE_THRESHOLD = 0.5
_RMS_BUFFER = HOP_SIZE * 4   # ~93ms — enough cycles at low frequencies for stable RMS


class PitchListener:
    def __init__(self):
        self._stream = None
        self._pitch_obj = None
        self._in_fvec = None
        self._out_fvec = None
        self._last_pitch_midi = 0.0
        self._last_confidence = 0.0
        self._rms_buf = np.zeros(_RMS_BUFFER, dtype=np.float32)
        self._rms_pos = 0

    @property
    def listening(self):
        return self._stream is not None and self._stream.active

    def start(self):
        # Create aubio pitch detector
        self._pitch_obj = _lib.new_aubio_pitch(
            b"yin", BUFFER_SIZE, HOP_SIZE, SAMPLE_RATE
        )
        _lib.aubio_pitch_set_unit(self._pitch_obj, b"midi")
        _lib.aubio_pitch_set_tolerance(self._pitch_obj, ctypes.c_float(0.15))

        # Allocate aubio fvecs
        self._in_fvec = _lib.new_fvec(HOP_SIZE)
        self._out_fvec = _lib.new_fvec(1)

        self._rms_buf = np.zeros(_RMS_BUFFER, dtype=np.float32)
        self._rms_pos = 0
        self._last_pitch_midi = 0.0
        self._last_confidence = 0.0

        def _callback(indata, frames, time, status):
            samples = indata[:, 0].copy()  # own copy; indata is reused by sounddevice

            # Write into circular RMS buffer for smooth signal display
            n = min(frames, HOP_SIZE)
            end = self._rms_pos + n
            if end <= _RMS_BUFFER:
                self._rms_buf[self._rms_pos:end] = samples[:n]
            else:
                split = _RMS_BUFFER - self._rms_pos
                self._rms_buf[self._rms_pos:] = samples[:split]
                self._rms_buf[:end - _RMS_BUFFER] = samples[split:n]
            self._rms_pos = end % _RMS_BUFFER

            # Copy samples into the aubio input fvec (single C memcpy — no Python loop)
            ctypes.memmove(self._in_fvec.contents.data, samples.ctypes.data, n * 4)

            # Run aubio pitch detection
            _lib.aubio_pitch_do(self._pitch_obj, self._in_fvec, self._out_fvec)
            self._last_pitch_midi = self._out_fvec.contents.data[0]
            self._last_confidence = _lib.aubio_pitch_get_confidence(self._pitch_obj)

        self._stream = sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="float32",
            blocksize=HOP_SIZE,
            callback=_callback,
        )
        self._stream.start()

    def get_buffer(self):
        """Return the RMS circular buffer for signal display."""
        return self._rms_buf.copy()

    def detect_pitch(self):
        """Return frequency in Hz from the latest aubio frame, or None if unconfident."""
        if self._last_confidence >= CONFIDENCE_THRESHOLD and self._last_pitch_midi > 0:
            hz = 440.0 * 2 ** ((self._last_pitch_midi - 69) / 12)
            return hz
        return None

    def stop(self):
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None
        if self._in_fvec is not None:
            _lib.del_fvec(self._in_fvec)
            self._in_fvec = None
        if self._out_fvec is not None:
            _lib.del_fvec(self._out_fvec)
            self._out_fvec = None
        if self._pitch_obj is not None:
            _lib.del_aubio_pitch(self._pitch_obj)
            self._pitch_obj = None


def get_rms(buffer):
    """Return RMS amplitude of buffer (0.0 – 1.0)."""
    return float(np.sqrt(np.mean(buffer ** 2)))