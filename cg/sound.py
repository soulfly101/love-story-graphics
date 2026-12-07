"""Music and sound effects, synthesised in code (no audio files needed).

Every sound is built sample by sample from simple waveforms: square and
triangle waves for the tunes, noise for rain and the bang. Pygame's mixer
only plays the finished buffers.

    music("happy" | "sad" | None)   - background tune, loops until changed
    play("horn" | "bang" | "engine") - one-shot effect
    loop("rain")                     - looping effect until stop_loops()
"""
import math
import random
from array import array

import pygame

RATE = 22050
_sounds = {}
_music_name = None
_music_channel = None
_loops = {}
enabled = False


# --- synthesis ----------------------------------------------------------------
def _freq(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def _wave(kind, phase):
    """One sample of a waveform; phase is in cycles."""
    p = phase % 1.0
    if kind == "square":
        return 1.0 if p < 0.5 else -1.0
    if kind == "triangle":
        return 4 * abs(p - 0.5) - 1
    if kind == "saw":
        return 2 * p - 1
    return math.sin(2 * math.pi * p)


def _note(midi, seconds, kind="triangle", volume=0.5):
    """A single note with a short attack and a fading tail (no clicks)."""
    n = int(seconds * RATE)
    if midi <= 0:
        return [0.0] * n
    f = _freq(midi)
    attack = int(0.01 * RATE)
    out = []
    for i in range(n):
        env = min(1.0, i / attack) * (1 - i / n) ** 1.5
        out.append(_wave(kind, f * i / RATE) * env * volume)
    return out


def _track(notes, unit, kind, volume):
    """Join (midi note, length in units) pairs into one long sample list."""
    out = []
    for midi, units in notes:
        out.extend(_note(midi, units * unit, kind, volume))
    return out


def _mix(*tracks):
    n = max(len(t) for t in tracks)
    out = [0.0] * n
    for t in tracks:
        for i, v in enumerate(t):
            out[i] += v
    return out


def _to_sound(samples):
    data = array("h", (int(max(-1.0, min(1.0, v)) * 32000) for v in samples))
    if pygame.mixer.get_init()[2] == 2:            # stereo device: duplicate channel
        stereo = array("h")
        for v in data:
            stereo.append(v)
            stereo.append(v)
        data = stereo
    return pygame.mixer.Sound(buffer=data.tobytes())


# --- the tunes (MIDI note numbers; 0 is a rest) -----------------------------------
def _happy():
    lead = [(72, 1), (76, 1), (79, 1), (76, 1), (84, 2), (79, 2),      # C
            (81, 1), (79, 1), (76, 1), (72, 1), (76, 2), (0, 2),       # Am
            (77, 1), (81, 1), (84, 1), (81, 1), (79, 2), (76, 2),      # F
            (74, 1), (76, 1), (77, 1), (74, 1), (72, 2), (0, 2)]       # G
    bass = []
    for root in (48, 45, 41, 43):
        bass += [(root, 2), (root + 7, 2), (root + 12, 2), (root + 7, 2)]
    return _mix(_track(lead, 0.2, "triangle", 0.42), _track(bass, 0.2, "square", 0.10))


def _sad():
    lead = [(69, 2), (72, 2), (76, 4),                                 # Am
            (77, 2), (76, 2), (72, 4),                                 # F
            (74, 2), (77, 2), (76, 2), (74, 2),                        # Dm
            (71, 4), (68, 4)]                                          # E
    bass = [(45, 8), (41, 8), (38, 8), (40, 8)]
    return _mix(_track(lead, 0.42, "triangle", 0.40), _track(bass, 0.42, "sine", 0.22))


# --- the effects --------------------------------------------------------------------
def _horn():
    beep = _mix(_note(69, 0.16, "square", 0.22), _note(73, 0.16, "square", 0.22))
    return beep + [0.0] * int(0.07 * RATE) + beep


def _bang():
    rng = random.Random(1)
    n = int(0.7 * RATE)
    return [(rng.uniform(-1, 1) * 0.7 + math.sin(2 * math.pi * 55 * i / RATE) * 0.5)
            * 0.85 * math.exp(-6.0 * i / n) for i in range(n)]


def _engine():
    """A starter motor that keeps failing: a low growl that pulses and dies."""
    n = int(1.7 * RATE)
    out = []
    for i in range(n):
        t = i / RATE
        pulse = 0.5 + 0.5 * math.sin(2 * math.pi * 7 * t)
        out.append(_wave("saw", (58 + 10 * pulse) * t) * 0.35 * pulse * min(1.0, (1.7 - t) * 4))
    return out


def _rain():
    rng = random.Random(2)
    n = int(2.0 * RATE)
    out, last = [], 0.0
    for _ in range(n):
        last = 0.6 * last + 0.4 * rng.uniform(-1, 1)   # soften the hiss a little
        out.append(last * 0.22)
    return out


_BUILDERS = {"happy": _happy, "sad": _sad, "horn": _horn, "bang": _bang,
             "engine": _engine, "rain": _rain}


# --- playback -------------------------------------------------------------------------
def init():
    """Start the mixer and build every sound. Silently does nothing if the
    computer has no audio device."""
    global enabled, _music_channel
    try:
        pygame.mixer.quit()
        pygame.mixer.init(RATE, -16, 1, 512)
        for name, build in _BUILDERS.items():
            _sounds[name] = _to_sound(build())
        _music_channel = pygame.mixer.Channel(0)
        pygame.mixer.set_reserved(1)
        enabled = True
    except pygame.error:
        enabled = False


def music(name):
    """Switch the background tune (no-op if it is already playing)."""
    global _music_name
    if not enabled or name == _music_name:
        return
    _music_name = name
    if name:
        _music_channel.play(_sounds[name], loops=-1, fade_ms=600)
        _music_channel.set_volume(0.6)
    else:
        _music_channel.fadeout(400)


def play(name):
    if enabled:
        _sounds[name].play()


def loop(name, volume=0.6):
    if enabled and name not in _loops:
        _loops[name] = _sounds[name].play(loops=-1, fade_ms=800)
        if _loops[name]:
            _loops[name].set_volume(volume)


def stop_loops():
    for channel in _loops.values():
        if channel:
            channel.fadeout(300)
    _loops.clear()


def pause(paused):
    if enabled:
        pygame.mixer.pause() if paused else pygame.mixer.unpause()
