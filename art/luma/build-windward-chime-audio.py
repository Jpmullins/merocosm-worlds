"""Render reusable mono bronze chime samples from the sculpture's tuning."""

from array import array
from json import loads
from math import exp, sin, tau
from pathlib import Path
from random import Random
import sys
from wave import open as wave_open


ROOT = Path(__file__).resolve().parents[2]
RECIPE = loads((ROOT / 'src/shared/luma-windward-chimes.json').read_text())
RATE = 24000
DURATION = 3.4
MODES = (
    (1, .63, 1.04), (1.0027, .12, 1.19), (2.756, .21, .43),
    (5.398, .11, .18), (8.936, .040, .067), (11.13, .014, .038),
)


def write_note(path, frequency):
    rng = Random(round(frequency * 100))
    samples = array('h')
    for i in range(round(RATE * DURATION)):
        t = i / RATE
        # A brief felt contact excites the bronze's bending modes.
        impact = rng.uniform(-1, 1) * .077 * exp(-t / .013)
        tone = sum(gain * sin(tau * frequency * ratio * t) * exp(-t / decay)
                   for ratio, gain, decay in MODES)
        envelope = (1 - exp(-t / .0028)) * min(1, (DURATION - t) / .12)
        samples.append(round((tone + impact) * envelope * 27800))
    if sys.byteorder != 'little':
        samples.byteswap()
    with wave_open(str(path), 'wb') as track:
        track.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        track.writeframes(samples.tobytes())


if __name__ == '__main__':
    output = ROOT / 'public/luma-audio'
    output.mkdir(parents=True, exist_ok=True)
    for note in RECIPE['notes']:
        write_note(output / note['file'], note['frequency'])
