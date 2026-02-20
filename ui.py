import tkinter as tk

from audio_in import PitchListener, get_rms
from audio_out import Drone
from scales import (
    NOTE_FREQS, NOTE_NAMES,
    MAJOR_SCALE, PENTATONIC_SCALE, CHROMATIC_SCALE,
    generate_group, pitch_to_degree,
)


def main():
    drone = Drone()
    pitch_listener = PitchListener()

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
    tk.Radiobutton(scale_frame, text="Major",      variable=scale_var, value="major",      font=("Helvetica", 14)).pack(side=tk.LEFT, padx=10)
    tk.Radiobutton(scale_frame, text="Pentatonic", variable=scale_var, value="pentatonic", font=("Helvetica", 14)).pack(side=tk.LEFT, padx=10)
    tk.Radiobutton(scale_frame, text="Chromatic",  variable=scale_var, value="chromatic",  font=("Helvetica", 14)).pack(side=tk.LEFT, padx=10)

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
            drone.start(NOTE_FREQS[drone_var.get()])
            drone_btn.config(text="Stop")

    drone_btn.config(command=toggle_drone)

    def on_drone_note_change(*args):
        if drone.playing:
            drone.start(NOTE_FREQS[drone_var.get()])

    drone_var.trace_add("write", on_drone_note_change)

    # Instructions
    tk.Label(frame, text="Set your drone, imagine the notes, then verify.", font=("Helvetica", 12)).pack(pady=(0, 20))

    # Degree display
    display_label = tk.Label(frame, text="—", font=("Helvetica", 48), width=12)
    display_label.pack(pady=(0, 20))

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

    tk.Button(frame, text="Next", font=("Helvetica", 14), command=next_group).pack(pady=(0, 10))
    root.bind("<space>", next_group)
    root.bind("<Return>", next_group)
    next_group()

    # --- Pitch feedback ---
    tk.Frame(frame, height=2, bd=1, relief=tk.SUNKEN).pack(fill=tk.X, padx=5, pady=15)
    tk.Label(frame, text="Pitch Feedback", font=("Helvetica", 14, "bold")).pack()
    tk.Label(frame, text="Sing a note — see the degree the app hears (chromatic, relative to drone).",
             font=("Helvetica", 11), fg="#555555").pack(pady=(2, 8))

    heard_label = tk.Label(frame, text="—", font=("Helvetica", 64, "bold"), fg="#1a5fa8", width=4)
    heard_label.pack(pady=(0, 10))

    signal_label = tk.Label(frame, text="", font=("Helvetica", 11), fg="#888888")
    signal_label.pack(pady=(0, 4))

    listen_btn = tk.Button(frame, text="Listen", font=("Helvetica", 14))
    listen_btn.pack(pady=(0, 10))

    polling = [False]

    def poll_pitch():
        if not polling[0]:
            return
        try:
            buf = pitch_listener.get_buffer()
            rms = get_rms(buf)
            bars = int(min(rms / 0.05, 1.0) * 10)
            freq = pitch_listener.detect_pitch()
            freq_str = f"  {freq:.0f} Hz" if freq else ""
            signal_label.config(text="Signal: " + "█" * bars + "░" * (10 - bars) + freq_str)
            degree = pitch_to_degree(freq, NOTE_FREQS[drone_var.get()])
            heard_label.config(text=degree if degree else "—")
        except Exception as e:
            signal_label.config(text=f"Error: {e}")
        finally:
            if polling[0]:
                root.after(100, poll_pitch)

    def toggle_listen():
        if polling[0]:
            polling[0] = False
            pitch_listener.stop()
            listen_btn.config(text="Listen")
            heard_label.config(text="—")
            signal_label.config(text="")
        else:
            polling[0] = True
            pitch_listener.start()
            listen_btn.config(text="Stop Listening")
            poll_pitch()

    listen_btn.config(command=toggle_listen)

    def on_close():
        drone.stop()
        pitch_listener.stop()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()
