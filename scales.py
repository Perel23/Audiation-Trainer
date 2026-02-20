import random

import numpy as np

NOTE_FREQS = {
    "C":  130.81, "C#": 138.59, "D":  146.83, "D#": 155.56,
    "E":  164.81, "F":  174.61, "F#": 185.00, "G":  196.00,
    "G#": 207.65, "A":  220.00, "A#": 233.08, "B":  246.94,
}
NOTE_NAMES = list(NOTE_FREQS.keys())

CHROMATIC_DEGREES = ["1", "2b", "2", "3b", "3", "4", "4#", "5", "6b", "6", "7b", "7"]

MAJOR_SCALE      = [1, 2, 3, 4, 5, 6, 7]
PENTATONIC_SCALE = [1, 2, 3, 5, 6]
CHROMATIC_SCALE  = ["1", "2b", "2", "3b", "3", "4", "4#", "5", "6b", "6", "7b", "7"]


def generate_group(scale, count, sort=True):
    indices = random.sample(range(len(scale)), count)
    if sort:
        indices.sort()
    return " - ".join(str(scale[i]) for i in indices)


def pitch_to_degree(freq, root_freq):
    """Return chromatic scale degree string for freq relative to root_freq, or None."""
    if freq is None or root_freq is None:
        return None
    semitones = round(12 * np.log2(freq / root_freq)) % 12
    return CHROMATIC_DEGREES[semitones]