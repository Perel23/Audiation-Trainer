# Audiation Trainer

A desktop ear training tool for vocalists. Practice audiating (internally hearing) scale degrees before singing them.

## How it works

1. Select a **scale** — Major, Pentatonic, or Chromatic.
2. Choose how many **notes** to practice at once (2–5).
3. Optionally enable **Sorted** to show notes in ascending scale order.
4. Set a **drone** note and hit **Play** to hear a continuous reference pitch.
5. Press **Next** (or Space / Enter) to get a random group of scale degrees.
6. Internally sing the notes before checking yourself.

## Requirements

- Python 3.8+
- [numpy](https://numpy.org/)
- [sounddevice](https://python-sounddevice.readthedocs.io/)

Install dependencies:

```bash
pip install numpy sounddevice
```

## Running

```bash
python main.py
```

## Scales

| Scale      | Degrees                                      |
|------------|----------------------------------------------|
| Major      | 1 2 3 4 5 6 7                                |
| Pentatonic | 1 2 3 5 6                                    |
| Chromatic  | 1 2b 2 3b 3 4 4# 5 6b 6 7b 7                 |