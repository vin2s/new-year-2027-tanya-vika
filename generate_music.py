"""Генератор новогодней мелодии (музыкальная шкатулка: «В лесу родилась ёлочка» + «Jingle Bells»)."""
import math
import struct
import wave
from pathlib import Path

SAMPLE_RATE = 22050

NOTE_FREQ = {
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23,
    "G4": 392.00, "A4": 440.00, "Bb4": 466.16, "B4": 493.88,
    "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46,
    "G5": 783.99, "A5": 880.00,
    "C3": 130.81, "F3": 174.61, "G3": 196.00, "A3": 220.00, "Bb3": 233.08,
}

MELODY_YOLOCHKA = (
    0.38,
    [
        ("C4", 1, "F3"), ("A4", 1, None), ("A4", 1, "C4"), ("G4", 1, None),
        ("A4", 1, "F3"), ("F4", 1, None), ("C4", 1, "C4"), ("C4", 1, None),
        ("C4", 1, "F3"), ("A4", 1, None), ("A4", 1, "C4"), ("Bb4", 1, None),
        ("G4", 1, "G3"), ("C5", 2.5, "C4"), (None, 0.5, None),
        ("C5", 1, "C3"), ("D4", 1, None), ("D4", 1, "Bb3"), ("Bb4", 1, None),
        ("Bb4", 1, "G3"), ("A4", 1, None), ("G4", 1, "C4"), ("F4", 1, None),
        ("C4", 1, "F3"), ("A4", 1, None), ("A4", 1, "C4"), ("G4", 1, None),
        ("A4", 1, "F3"), ("F4", 2.5, "F3"), (None, 1.0, None),
    ],
)

MELODY_JINGLE = (
    0.28,
    [
        ("E5", 1, "C3"), ("E5", 1, None), ("E5", 2, "G3"),
        ("E5", 1, "C3"), ("E5", 1, None), ("E5", 2, "G3"),
        ("E5", 1, "C3"), ("G5", 1, None), ("C5", 1.5, "G3"), ("D5", 0.5, None),
        ("E5", 3.5, "C3"), (None, 0.5, None),
        ("F5", 1, "F3"), ("F5", 1, None), ("F5", 1.5, "F3"), ("F5", 0.5, None),
        ("F5", 1, "C3"), ("E5", 1, None), ("E5", 1, "C3"), ("E5", 0.5, None), ("E5", 0.5, None),
        ("E5", 1, "G3"), ("D5", 1, None), ("D5", 1, "G3"), ("E5", 1, None),
        ("D5", 2, "G3"), ("G5", 2, "G3"),
        ("E5", 1, "C3"), ("E5", 1, None), ("E5", 2, "G3"),
        ("E5", 1, "C3"), ("E5", 1, None), ("E5", 2, "G3"),
        ("E5", 1, "C3"), ("G5", 1, None), ("C5", 1.5, "G3"), ("D5", 0.5, None),
        ("E5", 3.5, "C3"), (None, 0.5, None),
        ("F5", 1, "F3"), ("F5", 1, None), ("F5", 1.5, "F3"), ("F5", 0.5, None),
        ("F5", 1, "C3"), ("E5", 1, None), ("E5", 1, "C3"), ("E5", 0.5, None), ("E5", 0.5, None),
        ("G5", 1, "G3"), ("G5", 1, None), ("F5", 1, "G3"), ("D5", 1, None),
        ("C5", 3.5, "C3"), (None, 0.5, None),
    ],
)


def add_bell_note(buf: list[float], start_idx: int, freq: float, duration: float, volume: float) -> None:
    length = int(max(duration * 1.4, 0.45) * SAMPLE_RATE)
    attack = max(1, int(0.012 * SAMPLE_RATE))
    end_idx = min(len(buf), start_idx + length)
    for i in range(start_idx, end_idx):
        t = (i - start_idx) / SAMPLE_RATE
        env = ((i - start_idx) / attack) if (i - start_idx) < attack else math.exp(-t * 3.8)
        # Мягкий тембр музыкальной шкатулки (основная + 2-я и 3-я гармоники)
        val = (
            math.sin(2.0 * math.pi * freq * t)
            + 0.28 * math.sin(2.0 * math.pi * freq * 2.0 * t) * math.exp(-t * 2.0)
            + 0.08 * math.sin(2.0 * math.pi * freq * 3.0 * t) * math.exp(-t * 5.0)
        )
        buf[i] += val * env * volume


def build_wav(output_path: Path) -> None:
    melodies = [MELODY_YOLOCHKA, MELODY_JINGLE]
    total_sec = sum(sum(b * tempo for _, b, _ in notes) for tempo, notes in melodies) + 1.2
    buf = [0.0] * int(total_sec * SAMPLE_RATE)

    cursor = 0.0
    for tempo, notes in melodies:
        for note, beats, bass in notes:
            sec = beats * tempo
            idx = int(cursor * SAMPLE_RATE)
            if note and note in NOTE_FREQ:
                add_bell_note(buf, idx, NOTE_FREQ[note], sec, 0.36)
            if bass and bass in NOTE_FREQ:
                add_bell_note(buf, idx, NOTE_FREQ[bass], sec * 1.7, 0.16)
            cursor += sec

    peak = max((abs(x) for x in buf), default=1.0)
    scale = 0.9 / peak if peak > 0 else 1.0

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for sample in buf:
            clamped = max(-1.0, min(1.0, sample * scale))
            frames.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(bytes(frames))


if __name__ == "__main__":
    out = Path(__file__).parent / "assets" / "new_year_music.wav"
    build_wav(out)
    print(f"Created {out} ({out.stat().st_size} bytes)")
