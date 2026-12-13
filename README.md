# DARKFORGE — Techno Studio MVP

Free Windows desktop beat sequencer, with original procedural Kick, Clap, Hat and Acid synthesis and WAV export.

## Setup
1. Install Python 3.11 or 3.12 from https://www.python.org/downloads/ (check **Add Python to PATH**).
2. Open PowerShell in this folder.
3. Run:

```powershell
py -m pip install numpy simpleaudio
py main.py
```

If `simpleaudio` fails to install, run `py -m pip install numpy` instead. WAV export will still work, and you can open the WAV in any audio player.

## Controls
- Click purple/gray steps to toggle notes.
- **Generate** creates a new rhythmic variation.
- **Play** previews the audio (requires simpleaudio).
- **Stop** stops playback.
- **Export WAV** saves your original beat.

This is a basic algorithmic synthesizer, **not yet an AI model or full DAW**. Output is mono. Playback is offline-rendered, not a low-latency live engine.
