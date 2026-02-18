import random
import tkinter as tk

import numpy as np
import sounddevice as sd

# Note frequencies (octave 3 for a warm drone)
NOTE_FREQS = {
    "C":  130.81, "C#": 138.59, "D":  146.83, "D#": 155.56,
    "E":  164.81, "F":  174.61, "F#": 185.00, "G":  196.00,
    "G#": 207.65, "A":  220.00, "A#": 233.08, "B":  246.94,
}
NOTE_NAMES = list(NOTE_FREQS.keys())
SAMPLE_RATE = 44100


def generate_group(scale, count, sort=True):
    indices = random.sample(range(len(scale)), count)
    if sort:
        indices.sort()
    return " - ".join(str(scale[i]) for i in indices)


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
            # Sine wave with a gentle overtone for warmth
            signal = 0.7 * np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 2 * t)
            # Soft amplitude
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


def main():
    MAJOR_SCALE = [1, 2, 3, 4, 5, 6, 7]
    PENTATONIC_SCALE = [1, 2, 3, 5, 6]
    CHROMATIC_SCALE = ["1", "2b", "2", "3b", "3", "4", "4#", "5", "6b", "6", "7b", "7"]

    drone = Drone()

    root = tk.Tk()
    root.title("Vocal Audiation Trainer")
    root.resizable(False, False)

    frame = tk.Frame(root, padx=40, pady=30)
    frame.pack()

    # Title
    tk.Label(frame, text="Vocal Audiation Trainer", font=("Helvetica", 20, "bold")).pack(pady=(0, 15))

    # Scale selector
    scale_var = tk.StringVar(value="major")
    scale_frame = tk.Frame(frame)
    scale_frame.pack(pady=(0, 10))
    tk.Radiobutton(scale_frame, text="Major", variable=scale_var, value="major", font=("Helvetica", 14)).pack(side=tk.LEFT, padx=10)
    tk.Radiobutton(scale_frame, text="Pentatonic", variable=scale_var, value="pentatonic", font=("Helvetica", 14)).pack(side=tk.LEFT, padx=10)
    tk.Radiobutton(scale_frame, text="Chromatic", variable=scale_var, value="chromatic", font=("Helvetica", 14)).pack(side=tk.LEFT, padx=10)

    # Note count selector
    count_var = tk.IntVar(value=2)
    count_frame = tk.Frame(frame)
    count_frame.pack(pady=(0, 10))
    tk.Label(count_frame, text="Notes:", font=("Helvetica", 14)).pack(side=tk.LEFT, padx=(0, 5))
    for n in range(2, 6):
        tk.Radiobutton(count_frame, text=str(n), variable=count_var, value=n, font=("Helvetica", 14)).pack(side=tk.LEFT, padx=5)

    # Sorted checkbox
    sorted_var = tk.BooleanVar(value=True)
    tk.Checkbutton(frame, text="Sorted", variable=sorted_var, font=("Helvetica", 14)).pack(pady=(0, 10))

    # Drone selector
    drone_var = tk.StringVar(value="C")
    drone_frame = tk.Frame(frame)
    drone_frame.pack(pady=(0, 10))
    tk.Label(drone_frame, text="Drone:", font=("Helvetica", 14)).pack(side=tk.LEFT, padx=(0, 5))
    drone_menu = tk.OptionMenu(drone_frame, drone_var, *NOTE_NAMES)
    drone_menu.config(font=("Helvetica", 14))
    drone_menu.pack(side=tk.LEFT, padx=5)

    drone_btn = tk.Button(drone_frame, text="Play", font=("Helvetica", 14))
    drone_btn.pack(side=tk.LEFT, padx=5)

    def toggle_drone():
        if drone.playing:
            drone.stop()
            drone_btn.config(text="Play")
        else:
            freq = NOTE_FREQS[drone_var.get()]
            drone.start(freq)
            drone_btn.config(text="Stop")

    drone_btn.config(command=toggle_drone)

    # Restart drone on note change if already playing
    def on_drone_note_change(*args):
        if drone.playing:
            freq = NOTE_FREQS[drone_var.get()]
            drone.start(freq)

    drone_var.trace_add("write", on_drone_note_change)

    # Instructions
    tk.Label(frame, text="Set your drone, imagine the notes, then verify.", font=("Helvetica", 12)).pack(pady=(0, 20))

    # Pair display
    display_label = tk.Label(frame, text="—", font=("Helvetica", 48), width=12)
    display_label.pack(pady=(0, 20))

    # Next group action
    def next_group(event=None):
        scale_choice = scale_var.get()
        if scale_choice == "pentatonic":
            scale = PENTATONIC_SCALE
        elif scale_choice == "chromatic":
            scale = CHROMATIC_SCALE
        else:
            scale = MAJOR_SCALE
        count = min(count_var.get(), len(scale))
        display_label.config(text=generate_group(scale, count, sort=sorted_var.get()))

    # Button
    tk.Button(frame, text="Next", font=("Helvetica", 14), command=next_group).pack(pady=(0, 10))

    # Keyboard shortcuts
    root.bind("<space>", next_group)
    root.bind("<Return>", next_group)

    # Show on startup
    next_group()

    # Clean up drone on close
    def on_close():
        drone.stop()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
