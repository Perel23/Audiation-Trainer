# Audiation Trainer

A desktop ear training tool for vocalists. Practice audiating (internally hearing) scale degrees before singing them, then verify with real-time pitch detection.

## How it works

1. Select a **scale** — Major, Pentatonic, or Chromatic.
2. Choose how many **notes** to practice at once (2–5).
3. Optionally enable **Sorted** to show notes in ascending scale order.
4. Set a **drone** note and hit **Play** to hear a continuous reference pitch.
5. Press **Next** (or Space / Enter) to get a random group of scale degrees.
6. Internally sing the notes — then hit **Listen** and sing aloud to verify. The app shows the scale degree it hears in real time, relative to the drone.

## Requirements

- macOS (the pitch detector uses aubio via Homebrew)
- Python 3.8+
- [Homebrew](https://brew.sh/) aubio: `brew install aubio`
- Python packages: `pip install numpy sounddevice`

## Running

```bash
python main.py
```

## Scales

| Scale      | Degrees                       |
|------------|-------------------------------|
| Major      | 1 2 3 4 5 6 7                 |
| Pentatonic | 1 2 3 5 6                     |
| Chromatic  | 1 2b 2 3b 3 4 4# 5 6b 6 7b 7 |

## Pitch Feedback

Hit **Listen** to open the mic. Sing a note and the app displays its chromatic degree relative to the current drone (e.g. `3` for a major third, `4#` for a tritone). The signal bar shows mic activity.

> **macOS tip:** If the signal drops out on sustained notes, go to **System Settings → Sound → Input** and disable *Ambient Noise Reduction*.