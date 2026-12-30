from __future__ import annotations

import argparse
import json
import wave
from pathlib import Path
from typing import Callable

import numpy as np
from scipy import signal

SR = 48000
ROOT = Path(__file__).resolve().parent.parent
SFX_DIR = ROOT / "assets" / "sfx"
BGM_DIR = ROOT / "assets" / "bgm"
CATALOG_PATH = ROOT / "assets" / "catalog" / "audio_catalog.json"


def _stereo(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
    pan = float(np.clip(pan, -1.0, 1.0))
    left_gain = np.cos((pan + 1.0) * np.pi / 4.0)
    right_gain = np.sin((pan + 1.0) * np.pi / 4.0)
    return np.stack([mono * left_gain, mono * right_gain], axis=1)


def _write_wav(path: Path, stereo: np.ndarray, peak: float = 0.85) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    max_val = float(np.max(np.abs(stereo))) if stereo.size else 0.0
    if max_val > 1e-6:
        stereo = stereo * (peak / max_val)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return int(round(len(pcm) / SR * 1000))


def _lowpass(audio: np.ndarray, cutoff_hz: float, order: int = 3) -> np.ndarray:
    sos = signal.butter(order, cutoff_hz / (SR / 2.0), btype="low", output="sos")
    return signal.sosfiltfilt(sos, audio, axis=0)


def _bandpass(audio: np.ndarray, low_hz: float, high_hz: float, order: int = 2) -> np.ndarray:
    sos = signal.butter(
        order, [low_hz / (SR / 2.0), high_hz / (SR / 2.0)], btype="band", output="sos"
    )
    return signal.sosfilt(sos, audio)


def _env_ad(n: int, attack_ms: float = 4.0, decay_curve: float = 3.5) -> np.ndarray:
    a = max(1, int(SR * attack_ms / 1000.0))
    env = np.ones(n, dtype=np.float64)
    env[: min(a, n)] = np.linspace(0.0, 1.0, min(a, n))
    if n > a:
        env[a:] = np.exp(-decay_curve * np.linspace(0.0, 1.0, n - a))
    return env


def _soft_reverb(stereo: np.ndarray, mix: float = 0.16) -> np.ndarray:
    taps = [(0.023, 0.32), (0.041, 0.22), (0.067, 0.14), (0.097, 0.08)]
    wet = np.zeros_like(stereo)
    for delay_s, gain in taps:
        d = int(delay_s * SR)
        if d < len(stereo):
            wet[d:, 0] += stereo[:-d, 1] * gain
            wet[d:, 1] += stereo[:-d, 0] * gain
    return stereo * (1.0 - mix) + wet * mix


def _organic_sfx_polish(
    stereo: np.ndarray,
    *,
    lpf_hz: float = 3400.0,
    fade_in_ms: float = 10.0,
    fade_out_ms: float = 40.0,
    reverb_mix: float = 0.22,
) -> np.ndarray:
    """Warm, gentle editorial polish so SFX never sound harsh, clicky, or plastic."""
    out = _lowpass(stereo, lpf_hz, order=2)
    out = _soft_reverb(out, mix=reverb_mix)
    n = len(out)
    fi = min(n // 3, max(1, int(SR * fade_in_ms / 1000.0)))
    fo = min(n // 2, max(1, int(SR * fade_out_ms / 1000.0)))
    out[:fi] *= (np.linspace(0.0, 1.0, fi) ** 1.5)[:, None]
    out[-fo:] *= (np.linspace(1.0, 0.0, fo) ** 1.8)[:, None]
    return out


# ---------------------------------------------------------------------------
# SFX Generators (warm organic documentary palette — soft attack, rolled-off highs)
# ---------------------------------------------------------------------------

def make_pop() -> np.ndarray:
    # Warm wooden marimba/cork pop (no sharp sine chirp)
    dur = 0.16
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    freq = np.linspace(220.0, 440.0, n) * np.exp(-t * 2.2)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    wood = np.sin(phase) * np.exp(-t * 26.0) + 0.16 * np.sin(2.0 * phase) * np.exp(-t * 42.0)
    return _organic_sfx_polish(_stereo(wood, 0.0), lpf_hz=2400.0, fade_in_ms=6.0, fade_out_ms=35.0, reverb_mix=0.20)


def make_whoosh() -> np.ndarray:
    # Soft papery brush sweep
    dur = 0.30
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    rng = np.random.default_rng(101)
    noise = rng.standard_normal(n)
    lo = _bandpass(noise, 180, 520, order=2)
    mid = _bandpass(noise, 480, 1400, order=2)
    pos = np.sin(np.pi * t / dur) ** 1.7
    mono = (lo * 0.65 + mid * 0.75) * pos
    pan = np.linspace(-0.28, 0.28, n)
    st = np.stack([mono * np.cos((pan + 1.0) * np.pi / 4.0), mono * np.sin((pan + 1.0) * np.pi / 4.0)], axis=1)
    return _organic_sfx_polish(st, lpf_hz=2200.0, fade_in_ms=22.0, fade_out_ms=50.0, reverb_mix=0.24)


def make_scribble() -> np.ndarray:
    dur = 0.38
    n = int(SR * dur)
    rng = np.random.default_rng(202)
    raw = rng.standard_normal(n)
    filtered = _bandpass(raw, 1100, 4200, order=2)
    mono = np.zeros(n, dtype=np.float64)
    strokes = [(0.00, 0.10, 0.9), (0.12, 0.24, 1.0), (0.26, 0.36, 0.78)]
    for s0, s1, amp in strokes:
        i0, i1 = int(s0 * SR), int(s1 * SR)
        m = i1 - i0
        window = np.hanning(m) ** 0.7
        # subtle friction flutter
        tt = np.linspace(0, s1 - s0, m)
        flutter = 0.75 + 0.25 * np.sin(2 * np.pi * 38.0 * tt)
        mono[i0:i1] += filtered[i0:i1] * window * flutter * amp
    return _stereo(mono, 0.05)


def make_thud() -> np.ndarray:
    dur = 0.24
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    freq = 145.0 * np.exp(-t * 16.0) + 46.0
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-t * 13.0)
    punch = np.sin(2 * np.pi * 210 * t) * np.exp(-t * 40.0) * 0.45
    rng = np.random.default_rng(303)
    impact_noise = _bandpass(rng.standard_normal(n), 180, 900, order=2) * np.exp(-t * 55.0) * 0.35
    mono = body + punch + impact_noise
    return _stereo(np.tanh(mono * 1.5), 0.0)


def make_ding() -> np.ndarray:
    dur = 0.48
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    partials = [
        (880.0, 1.0, 5.2),
        (1318.5, 0.42, 7.0),
        (1760.0, 0.26, 9.2),
        (2637.0, 0.14, 13.0),
    ]
    mono = np.zeros(n, dtype=np.float64)
    for f, amp, dec in partials:
        mono += amp * np.sin(2 * np.pi * f * t) * np.exp(-t * dec)
    env = np.minimum(1.0, t / 0.004)
    return _soft_reverb(_stereo(mono * env, 0.0), mix=0.22)


def make_error() -> np.ndarray:
    # Soft muted wooden marimba two-note downward drop (replaces harsh digital buzz)
    dur = 0.38
    n = int(SR * dur)
    mono = np.zeros(n, dtype=np.float64)
    notes = [(0.00, 0.17, 349.23), (0.14, 0.36, 261.63)]
    for s0, s1, freq in notes:
        i0, i1 = int(s0 * SR), int(s1 * SR)
        m = i1 - i0
        t = np.linspace(0.0, s1 - s0, m, endpoint=False)
        sig = (
            np.sin(2 * np.pi * freq * t)
            + 0.18 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 14.0)
        )
        env = np.minimum(1.0, t / 0.012) * np.exp(-t * 11.0)
        mono[i0:i1] += sig * env
    return _organic_sfx_polish(_stereo(mono, 0.0), lpf_hz=1800.0, fade_in_ms=10.0, fade_out_ms=50.0, reverb_mix=0.25)


# ---------------------------------------------------------------------------
# BGM Loop Generators (soft warm instrumentation, speech-safe low-pass)
# ---------------------------------------------------------------------------

def _midi_to_hz(note: float) -> float:
    return 440.0 * (2.0 ** ((note - 69.0) / 12.0))


def _place(buf: np.ndarray, sample: np.ndarray, start_s: float) -> None:
    i0 = int(round(start_s * SR)) % len(buf)
    n = len(sample)
    if i0 + n <= len(buf):
        buf[i0 : i0 + n] += sample
    else:
        first = len(buf) - i0
        buf[i0:] += sample[:first]
        buf[: n - first] += sample[first:]


def _pluck(freq: float, dur_s: float, bright: float = 0.35, decay: float = 5.5) -> np.ndarray:
    n = int(SR * dur_s)
    t = np.linspace(0.0, dur_s, n, endpoint=False)
    sig = (
        np.sin(2 * np.pi * freq * t)
        + bright * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 9.0)
        + 0.12 * np.sin(2 * np.pi * 3 * freq * t) * np.exp(-t * 14.0)
    )
    env = np.minimum(1.0, t / 0.004) * np.exp(-t * decay)
    return sig * env


def _warm_pad_chord(freqs: list[float], dur_s: float) -> np.ndarray:
    n = int(SR * dur_s)
    t = np.linspace(0.0, dur_s, n, endpoint=False)
    sig = np.zeros(n, dtype=np.float64)
    for f in freqs:
        sig += (
            0.55 * np.sin(2 * np.pi * f * t)
            + 0.25 * np.sin(2 * np.pi * (f * 1.002) * t)
            + 0.14 * np.sin(2 * np.pi * (f * 2.0) * t) * np.exp(-t * 1.2)
        )
    atk = min(int(0.18 * SR), n // 3)
    rel = min(int(0.28 * SR), n // 3)
    env = np.ones(n, dtype=np.float64)
    env[:atk] = np.linspace(0.0, 1.0, atk) ** 1.3
    env[-rel:] = np.linspace(1.0, 0.0, rel) ** 1.5
    return (sig / max(1, len(freqs))) * env


def _soft_bass(freq: float, dur_s: float) -> np.ndarray:
    n = int(SR * dur_s)
    t = np.linspace(0.0, dur_s, n, endpoint=False)
    sig = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * 2 * freq * t) * np.exp(-t * 8.0)
    env = np.minimum(1.0, t / 0.006) * np.exp(-t * 4.2)
    return sig * env


def _kick(dur_s: float = 0.16) -> np.ndarray:
    n = int(SR * dur_s)
    t = np.linspace(0.0, dur_s, n, endpoint=False)
    freq = 120.0 * np.exp(-t * 22.0) + 48.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(phase) * np.exp(-t * 16.0)


def _shaker(rng: np.random.Generator, dur_s: float = 0.06) -> np.ndarray:
    n = int(SR * dur_s)
    t = np.linspace(0.0, dur_s, n, endpoint=False)
    noise = _bandpass(rng.standard_normal(n), 2800, 5200, order=2)
    return noise * np.exp(-t * 58.0)


def make_bgm_curious() -> np.ndarray:
    # 12 bars at 120 BPM = 24.0s seamless loop
    bpm = 120.0
    beat = 60.0 / bpm
    total_s = 16 * 2 * beat  # 16s? Let's make 12 bars = 48 beats = 24s
    total_s = 48 * beat
    buf = np.zeros((int(SR * total_s), 2), dtype=np.float64)
    prog = [
        (48, [60, 64, 67, 71]),  # Cmaj7
        (45, [57, 60, 64, 69]),  # Am7
        (41, [53, 57, 60, 64]),  # Fmaj7
        (43, [55, 59, 62, 67]),  # G7
    ]
    arp_pattern = [0, 1, 2, 3, 2, 1, 3, 2]
    rng = np.random.default_rng(11)
    for bar in range(12):
        bass_midi, chord = prog[bar % 4]
        t0 = bar * 4 * beat
        _place(buf, _stereo(_soft_bass(_midi_to_hz(bass_midi), beat * 1.4) * 0.36, 0.0), t0)
        _place(buf, _stereo(_soft_bass(_midi_to_hz(bass_midi + 7), beat * 1.1) * 0.24, 0.0), t0 + 2 * beat)
        for step, idx in enumerate(arp_pattern):
            note = chord[idx] + (12 if step in (3, 7) else 0)
            pan = -0.25 if step % 2 == 0 else 0.25
            vel = 0.20 if step % 2 == 0 else 0.14
            _place(buf, _stereo(_pluck(_midi_to_hz(note), 0.32, bright=0.38, decay=6.5) * vel, pan), t0 + step * 0.5 * beat)
        for s in range(4):
            _place(buf, _stereo(_shaker(rng) * 0.04, 0.3 if s % 2 else -0.3), t0 + (s + 0.5) * beat)
    return _lowpass(_soft_reverb(buf, mix=0.22), 2600.0)


def make_bgm_intense() -> np.ndarray:
    # 12 bars at 128 BPM = 22.5s seamless loop
    bpm = 128.0
    beat = 60.0 / bpm
    total_s = 48 * beat
    buf = np.zeros((int(SR * total_s), 2), dtype=np.float64)
    prog = [
        (38, [50, 53, 57]),  # Dm
        (38, [50, 53, 57]),  # Dm
        (34, [46, 50, 53]),  # Bb
        (33, [45, 49, 52]),  # A
    ]
    rng = np.random.default_rng(22)
    for bar in range(12):
        bass_midi, chord = prog[bar % 4]
        t0 = bar * 4 * beat
        # Driving eighth-note muted bass pulse
        for e in range(8):
            accent = 0.36 if e % 2 == 0 else 0.22
            n_midi = bass_midi + (12 if e == 7 else 0)
            _place(buf, _stereo(_soft_bass(_midi_to_hz(n_midi), beat * 0.42) * accent, 0.0), t0 + e * 0.5 * beat)
        # Soft low-passed marching kick on beats 0, 2, and pickup 3.5
        for kb, amp in [(0.0, 0.32), (2.0, 0.28), (3.5, 0.16)]:
            _place(buf, _stereo(_kick(0.15) * amp, 0.0), t0 + kb * beat)
        # Subtle tense ostinato pluck
        for s in range(4):
            note = chord[s % len(chord)] + 12
            _place(buf, _stereo(_pluck(_midi_to_hz(note), 0.24, bright=0.3, decay=8.5) * 0.14, 0.2 if s % 2 else -0.2), t0 + (s + 0.5) * beat)
        # Soft pad swell per bar
        pad_freqs = [_midi_to_hz(m + 12) for m in chord]
        _place(buf, _stereo(_warm_pad_chord(pad_freqs, 4 * beat) * 0.15, 0.0), t0)
        for s in range(8):
            _place(buf, _stereo(_shaker(rng, 0.045) * (0.045 if s % 2 else 0.025), 0.35), t0 + s * 0.5 * beat)
    return _lowpass(_soft_reverb(buf, mix=0.18), 2400.0)


def make_bgm_sarcastic() -> np.ndarray:
    # 12 bars at 112 BPM = ~25.7s seamless loop (bouncy cheeky groove)
    bpm = 112.0
    beat = 60.0 / bpm
    total_s = 48 * beat
    buf = np.zeros((int(SR * total_s), 2), dtype=np.float64)
    walk = [
        [48, 52, 55, 54],  # C cheeky walk
        [45, 48, 52, 51],  # Am walk
        [50, 53, 57, 56],  # Dm walk
        [43, 47, 50, 49],  # G walk
    ]
    stabs = [
        [60, 63, 67],
        [57, 60, 64],
        [62, 65, 69],
        [55, 59, 62],
    ]
    rng = np.random.default_rng(33)
    for bar in range(12):
        w = walk[bar % 4]
        ch = stabs[bar % 4]
        t0 = bar * 4 * beat
        for b, bm in enumerate(w):
            _place(buf, _stereo(_pluck(_midi_to_hz(bm), 0.28, bright=0.45, decay=7.0) * 0.32, -0.1), t0 + b * beat)
        # Off-beat comedic staccato chord bounces
        for ob in (0.5, 1.5, 2.75, 3.5):
            freqs = [_midi_to_hz(m) for m in ch]
            ch_sig = sum(_pluck(f, 0.16, bright=0.35, decay=11.0) for f in freqs) / len(freqs)
            _place(buf, _stereo(ch_sig * 0.18, 0.22 if ob < 2 else -0.22), t0 + ob * beat)
        _place(buf, _stereo(_shaker(rng) * 0.04, 0.2), t0 + 1.0 * beat)
        _place(buf, _stereo(_shaker(rng) * 0.04, -0.2), t0 + 3.0 * beat)
    return _lowpass(_soft_reverb(buf, mix=0.17), 2700.0)


def make_bgm_relief() -> np.ndarray:
    # 8 bars at 92 BPM = ~20.9s warm electric-piano loop
    bpm = 92.0
    beat = 60.0 / bpm
    total_s = 32 * beat
    buf = np.zeros((int(SR * total_s), 2), dtype=np.float64)
    prog = [
        (41, [53, 57, 60, 64]),  # Fmaj7
        (43, [55, 59, 62, 65]),  # G7
        (45, [57, 60, 64, 67]),  # Am7
        (48, [60, 64, 67, 71]),  # Cmaj7
    ]
    for bar in range(8):
        bm, chord = prog[bar % 4]
        t0 = bar * 4 * beat
        freqs = [_midi_to_hz(m) for m in chord]
        _place(buf, _stereo(_warm_pad_chord(freqs, 4 * beat) * 0.34, 0.0), t0)
        _place(buf, _stereo(_soft_bass(_midi_to_hz(bm), 3.6 * beat) * 0.28, 0.0), t0)
        # Gentle bell-like top notes
        for i, offset in enumerate([0.0, 1.5, 2.5]):
            nm = chord[(i + 1) % len(chord)] + 12
            _place(buf, _stereo(_pluck(_midi_to_hz(nm), 0.75, bright=0.18, decay=3.6) * 0.14, -0.22 + i * 0.22), t0 + offset * beat)
    return _lowpass(_soft_reverb(buf, mix=0.28), 2200.0)


def make_page_turn() -> np.ndarray:
    dur = 0.30
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    rng = np.random.default_rng(404)
    raw = rng.standard_normal(n)
    lo = _bandpass(raw, 600, 1800, order=2)
    hi = _bandpass(raw, 1800, 4800, order=2)
    env = np.sin(np.pi * t / dur) ** 1.25
    flutter = 0.72 + 0.28 * np.sin(2 * np.pi * 22.0 * t)
    mono = (lo * 0.5 + hi * 0.85) * env * flutter
    pan = np.linspace(-0.35, 0.35, n)
    return np.stack([mono * np.cos((pan + 1.0) * np.pi / 4.0), mono * np.sin((pan + 1.0) * np.pi / 4.0)], axis=1)


def make_trumpet() -> np.ndarray:
    dur = 0.46
    n = int(SR * dur)
    mono = np.zeros(n, dtype=np.float64)
    notes = [(0.0, 0.11, 523.25), (0.11, 0.22, 659.25), (0.22, 0.44, 783.99)]
    for s0, s1, freq in notes:
        i0, i1 = int(s0 * SR), int(s1 * SR)
        m = i1 - i0
        t = np.linspace(0.0, s1 - s0, m, endpoint=False)
        sig = (
            np.sin(2 * np.pi * freq * t)
            + 0.52 * np.sin(4 * np.pi * freq * t)
            + 0.28 * np.sin(6 * np.pi * freq * t)
            + 0.14 * np.sin(8 * np.pi * freq * t)
        )
        env = np.minimum(1.0, t / 0.012) * np.exp(-t * 3.8)
        if m > 200:
            env[-200:] *= np.linspace(1.0, 0.0, 200)
        mono[i0:i1] += np.tanh(sig * 0.9) * env
    return _soft_reverb(_lowpass(_stereo(mono, 0.0), 3200.0), mix=0.22)


def make_drumroll() -> np.ndarray:
    dur = 0.68
    n = int(SR * dur)
    rng = np.random.default_rng(505)
    mono = np.zeros(n, dtype=np.float64)
    # Rapidly accelerating soft snare hits + crisp accent hit
    t_cur = 0.0
    dt = 0.055
    while t_cur < 0.54:
        i0 = int(t_cur * SR)
        m = min(int(0.06 * SR), n - i0)
        tt = np.linspace(0.0, m / SR, m, endpoint=False)
        amp = 0.28 + 0.58 * (t_cur / 0.54) ** 1.4
        snare = _bandpass(rng.standard_normal(m), 900, 3800, order=2) * np.exp(-tt * 65.0)
        body = np.sin(2 * np.pi * 195 * tt) * np.exp(-tt * 50.0) * 0.35
        mono[i0 : i0 + m] += (snare + body) * amp
        t_cur += dt
        dt = max(0.028, dt * 0.94)
    # Final rim/hit accent
    i0 = int(0.55 * SR)
    m = n - i0
    tt = np.linspace(0.0, m / SR, m, endpoint=False)
    hit = _bandpass(rng.standard_normal(m), 700, 4200, order=2) * np.exp(-tt * 38.0) + np.sin(2 * np.pi * 150 * tt) * np.exp(-tt * 28.0) * 0.6
    mono[i0:] += hit * 1.1
    return _soft_reverb(_stereo(mono, 0.0), mix=0.14)


def make_bgm_baroque() -> np.ndarray:
    # 12 bars at 120 BPM = 24s lively G-major harpsichord/pizzicato loop
    bpm = 120.0
    beat = 60.0 / bpm
    total_s = 48 * beat
    buf = np.zeros((int(SR * total_s), 2), dtype=np.float64)
    prog = [
        (43, [55, 59, 62, 67]),  # G
        (40, [52, 55, 59, 64]),  # Em
        (48, [55, 60, 64, 67]),  # C
        (50, [57, 62, 66, 69]),  # D
    ]
    pattern = [0, 2, 1, 3, 2, 3, 1, 2]
    for bar in range(12):
        bm, chord = prog[bar % 4]
        t0 = bar * 4 * beat
        # Harpsichord bass notes
        for b_off, m_off in [(0.0, 0), (1.0, 7), (2.0, 0), (3.0, 12)]:
            _place(buf, _stereo(_pluck(_midi_to_hz(bm + m_off), 0.36, bright=0.52, decay=6.5) * 0.25, -0.15), t0 + b_off * beat)
        # Bouncy baroque arpeggio
        for step, idx in enumerate(pattern):
            note = chord[idx] + (12 if step in (3, 5) else 0)
            pan = 0.28 if step % 2 else -0.22
            _place(buf, _stereo(_pluck(_midi_to_hz(note), 0.22, bright=0.58, decay=9.5) * 0.16, pan), t0 + step * 0.5 * beat)
    return _lowpass(_soft_reverb(buf, mix=0.22), 2550.0)


def make_bgm_epic() -> np.ndarray:
    # 8 bars at 96 BPM = 20s stately low-string + timpani loop in D minor
    bpm = 96.0
    beat = 60.0 / bpm
    total_s = 32 * beat
    buf = np.zeros((int(SR * total_s), 2), dtype=np.float64)
    prog = [
        (38, [50, 53, 57]),  # Dm
        (34, [46, 50, 53]),  # Bb
        (36, [48, 52, 55]),  # C
        (33, [45, 49, 52]),  # A
    ]
    for bar in range(8):
        bm, chord = prog[bar % 4]
        t0 = bar * 4 * beat
        # Deep cello/brass pad
        _place(buf, _stereo(_warm_pad_chord([_midi_to_hz(m) for m in chord], 4 * beat) * 0.32, 0.0), t0)
        _place(buf, _stereo(_warm_pad_chord([_midi_to_hz(bm), _midi_to_hz(bm + 7)], 4 * beat) * 0.26, 0.0), t0)
        # Stately timpani pulse on beats 0 and 2.5
        _place(buf, _stereo(_kick(0.32) * 0.42, -0.1), t0)
        _place(buf, _stereo(_kick(0.24) * 0.24, 0.12), t0 + 2.5 * beat)
        # Noble slow horn fifth motif
        _place(buf, _stereo(_pluck(_midi_to_hz(chord[0] + 12), 1.4, bright=0.22, decay=2.4) * 0.16, 0.15), t0 + 0.5 * beat)
        _place(buf, _stereo(_pluck(_midi_to_hz(chord[2] + 12), 1.4, bright=0.22, decay=2.4) * 0.14, -0.15), t0 + 2.0 * beat)
    return _lowpass(_soft_reverb(buf, mix=0.28), 2100.0)


# ---------------------------------------------------------------------------
# Expanded V2.2 SFX Generators
# ---------------------------------------------------------------------------

def make_typewriter() -> np.ndarray:
    dur = 0.62
    n = int(SR * dur)
    rng = np.random.default_rng(606)
    mono = np.zeros(n, dtype=np.float64)
    # 5 crisp mechanical key clacks
    key_times = [0.02, 0.10, 0.17, 0.26, 0.34]
    for idx, kt in enumerate(key_times):
        i0 = int(kt * SR)
        m = min(int(0.032 * SR), n - i0)
        tt = np.linspace(0.0, m / SR, m, endpoint=False)
        click = _bandpass(rng.standard_normal(m), 1800, 6200, order=2) * np.exp(-tt * 140.0)
        metal = np.sin(2 * np.pi * (2400 + idx * 140) * tt) * np.exp(-tt * 110.0) * 0.28
        mono[i0 : i0 + m] += (click * 1.1 + metal) * (0.82 + 0.18 * (idx % 2))
    # Carriage return ping at end
    i_bell = int(0.42 * SR)
    mb = n - i_bell
    tb = np.linspace(0.0, mb / SR, mb, endpoint=False)
    bell = (
        np.sin(2 * np.pi * 2349.3 * tb) * np.exp(-tb * 14.0)
        + 0.45 * np.sin(2 * np.pi * 4698.6 * tb) * np.exp(-tb * 22.0)
    )
    mono[i_bell:] += bell * 0.52
    return _soft_reverb(_stereo(mono, 0.05), mix=0.14)


def make_stamp_slam() -> np.ndarray:
    dur = 0.34
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    rng = np.random.default_rng(607)
    # Heavy desk thump + crisp ink-pad slap
    freq = 170.0 * np.exp(-t * 20.0) + 42.0
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    sub = np.sin(phase) * np.exp(-t * 11.5)
    slap = _bandpass(rng.standard_normal(n), 600, 2600, order=2) * np.exp(-t * 75.0) * 0.9
    wood = np.sin(2 * np.pi * 290.0 * t) * np.exp(-t * 32.0) * 0.45
    mono = np.tanh((sub * 1.15 + slap + wood) * 1.35)
    return _soft_reverb(_stereo(mono, 0.0), mix=0.12)


def make_camera_shutter() -> np.ndarray:
    dur = 0.28
    n = int(SR * dur)
    rng = np.random.default_rng(608)
    mono = np.zeros(n, dtype=np.float64)
    # Two-stage mechanical leaf shutter click
    for t0, f_lo, f_hi, amp in [(0.01, 2200, 7000, 1.0), (0.065, 1400, 5200, 0.85)]:
        i0 = int(t0 * SR)
        m = min(int(0.035 * SR), n - i0)
        tt = np.linspace(0.0, m / SR, m, endpoint=False)
        snap = _bandpass(rng.standard_normal(m), f_lo, f_hi, order=2) * np.exp(-tt * 150.0)
        spring = np.sin(2 * np.pi * 1650 * tt) * np.exp(-tt * 95.0) * 0.25
        mono[i0 : i0 + m] += (snap + spring) * amp
    # Subtle vintage flash recharge shimmer
    i_fl = int(0.08 * SR)
    mf = n - i_fl
    tf = np.linspace(0.0, mf / SR, mf, endpoint=False)
    sweep = np.linspace(1900.0, 4400.0, mf)
    ph = 2.0 * np.pi * np.cumsum(sweep) / SR
    mono[i_fl:] += np.sin(ph) * np.exp(-tf * 14.0) * 0.14
    return _stereo(mono, 0.0)


def make_record_scratch() -> np.ndarray:
    # Gentle muted tape-stop dip (soft, documentary-friendly comedic pause)
    dur = 0.32
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    freq = 420.0 * np.exp(-t * 7.5) + 95.0
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    sig = np.sin(phase) + 0.18 * np.sin(2 * phase)
    rng = np.random.default_rng(609)
    brush = _bandpass(rng.standard_normal(n), 450, 1600, order=2) * 0.18
    env = np.sin(np.pi * t / dur) ** 1.2
    mono = (sig * 0.72 + brush) * env
    return _organic_sfx_polish(_stereo(mono, 0.0), lpf_hz=1800.0, fade_in_ms=12.0, fade_out_ms=45.0, reverb_mix=0.22)


def make_clock_tick() -> np.ndarray:
    dur = 0.52
    n = int(SR * dur)
    rng = np.random.default_rng(610)
    mono = np.zeros(n, dtype=np.float64)
    # Antique tick (higher) + tock (lower)
    for t0, f0, amp in [(0.02, 2150.0, 0.95), (0.27, 1680.0, 0.82)]:
        i0 = int(t0 * SR)
        m = min(int(0.055 * SR), n - i0)
        tt = np.linspace(0.0, m / SR, m, endpoint=False)
        wood = np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 95.0)
        click = _bandpass(rng.standard_normal(m), 2400, 6400, order=2) * np.exp(-tt * 170.0) * 0.65
        mono[i0 : i0 + m] += (wood + click) * amp
    return _soft_reverb(_stereo(mono, 0.0), mix=0.14)


def make_cash_register() -> np.ndarray:
    dur = 0.58
    n = int(SR * dur)
    rng = np.random.default_rng(611)
    mono = np.zeros(n, dtype=np.float64)
    # Mechanical drawer clack
    i0 = int(0.01 * SR)
    m0 = int(0.06 * SR)
    t0 = np.linspace(0.0, m0 / SR, m0, endpoint=False)
    mono[i0 : i0 + m0] += _bandpass(rng.standard_normal(m0), 1200, 4800, order=2) * np.exp(-t0 * 80.0) * 0.75
    # Bright dual coin/bell cha-ching
    for start_s, base_f, amp in [(0.08, 2093.0, 0.72), (0.14, 2637.0, 0.88)]:
        ib = int(start_s * SR)
        mb = n - ib
        tb = np.linspace(0.0, mb / SR, mb, endpoint=False)
        bell = (
            np.sin(2 * np.pi * base_f * tb) * np.exp(-tb * 7.5)
            + 0.45 * np.sin(2 * np.pi * base_f * 2.02 * tb) * np.exp(-tb * 12.0)
            + 0.22 * np.sin(2 * np.pi * base_f * 3.01 * tb) * np.exp(-tb * 18.0)
        )
        mono[ib:] += bell * amp * np.minimum(1.0, tb / 0.003)
    return _soft_reverb(_stereo(mono, 0.05), mix=0.22)


def make_cannon_boom() -> np.ndarray:
    dur = 0.82
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    rng = np.random.default_rng(612)
    freq = 115.0 * np.exp(-t * 9.5) + 34.0
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    thump = np.sin(phase) * np.exp(-t * 4.8)
    rumble = _lowpass(rng.standard_normal(n), 420.0, order=2) * np.exp(-t * 3.8) * 1.15
    crack = _bandpass(rng.standard_normal(n), 500, 2200, order=2) * np.exp(-t * 32.0) * 0.75
    mono = np.tanh((thump * 1.1 + rumble + crack) * 1.35)
    return _soft_reverb(_lowpass(_stereo(mono, 0.0), 1800.0), mix=0.26)


def make_swoosh_fast() -> np.ndarray:
    dur = 0.18
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    rng = np.random.default_rng(613)
    raw = rng.standard_normal(n)
    mid = _bandpass(raw, 900, 3200, order=2)
    hi = _bandpass(raw, 2200, 5600, order=2)
    env = np.sin(np.pi * t / dur) ** 1.35
    mono = (mid * 0.75 + hi * 0.65) * env
    pan = np.linspace(-0.55, 0.55, n)
    return np.stack([mono * np.cos((pan + 1.0) * np.pi / 4.0), mono * np.sin((pan + 1.0) * np.pi / 4.0)], axis=1)


def make_chime_reveal() -> np.ndarray:
    dur = 0.76
    n = int(SR * dur)
    mono = np.zeros(n, dtype=np.float64)
    # Warm rising Cmaj9 arpeggio shimmer
    notes = [(0.00, 523.25), (0.07, 659.25), (0.14, 783.99), (0.21, 987.77), (0.28, 1174.66)]
    for s0, f in notes:
        i0 = int(s0 * SR)
        m = n - i0
        tt = np.linspace(0.0, m / SR, m, endpoint=False)
        tone = (
            np.sin(2 * np.pi * f * tt) * np.exp(-tt * 5.2)
            + 0.30 * np.sin(2 * np.pi * f * 2.0 * tt) * np.exp(-tt * 8.5)
        )
        mono[i0:] += tone * np.minimum(1.0, tt / 0.006) * 0.45
    return _soft_reverb(_stereo(mono, 0.0), mix=0.30)


# ---------------------------------------------------------------------------
# Expanded V2.2 BGM Loop Generators
# ---------------------------------------------------------------------------

def make_bgm_mystery() -> np.ndarray:
    # 12 bars at 104 BPM (~27.7s) sneaky pizzicato bass + soft vibraphone in A minor
    bpm = 104.0
    beat = 60.0 / bpm
    total_s = 48 * beat
    buf = np.zeros((int(SR * total_s), 2), dtype=np.float64)
    walks = [
        [45, 48, 52, 51],  # Am chromatic sneak
        [45, 48, 50, 49],
        [41, 45, 48, 47],  # Fmaj
        [40, 44, 47, 46],  # E7
    ]
    vibes = [
        [69, 72, 76],
        [67, 71, 74],
        [65, 69, 72],
        [64, 68, 71],
    ]
    rng = np.random.default_rng(701)
    for bar in range(12):
        w = walks[bar % 4]
        vc = vibes[bar % 4]
        t0 = bar * 4 * beat
        for b, note in enumerate(w):
            _place(buf, _stereo(_pluck(_midi_to_hz(note), 0.32, bright=0.30, decay=7.5) * 0.34, -0.12), t0 + b * beat)
        # Mysteriously floating off-beat vibraphone tones
        if bar % 2 == 0:
            _place(buf, _stereo(_pluck(_midi_to_hz(vc[0]), 0.9, bright=0.16, decay=3.0) * 0.16, 0.25), t0 + 1.5 * beat)
            _place(buf, _stereo(_pluck(_midi_to_hz(vc[2]), 0.8, bright=0.16, decay=3.2) * 0.14, -0.25), t0 + 3.0 * beat)
        else:
            _place(buf, _stereo(_pluck(_midi_to_hz(vc[1]), 0.85, bright=0.16, decay=3.2) * 0.15, 0.18), t0 + 2.5 * beat)
        _place(buf, _stereo(_shaker(rng, 0.04) * 0.03, 0.22), t0 + 0.5 * beat)
        _place(buf, _stereo(_shaker(rng, 0.04) * 0.03, -0.22), t0 + 2.5 * beat)
    return _lowpass(_soft_reverb(buf, mix=0.28), 2300.0)


def make_bgm_somber() -> np.ndarray:
    # 8 bars at 76 BPM (~25.3s) reflective minor cello/pad swell + sparse piano in C minor
    bpm = 76.0
    beat = 60.0 / bpm
    total_s = 32 * beat
    buf = np.zeros((int(SR * total_s), 2), dtype=np.float64)
    prog = [
        (36, [48, 51, 55, 60]),  # Cm
        (32, [44, 48, 51, 55]),  # Abmaj7
        (34, [46, 50, 53, 58]),  # Bb
        (31, [43, 46, 50, 55]),  # Gm
    ]
    for bar in range(8):
        bm, chord = prog[bar % 4]
        t0 = bar * 4 * beat
        _place(buf, _stereo(_warm_pad_chord([_midi_to_hz(m) for m in chord], 4 * beat) * 0.34, 0.0), t0)
        _place(buf, _stereo(_warm_pad_chord([_midi_to_hz(bm)], 4 * beat) * 0.24, 0.0), t0)
        # Sparse contemplative piano drops
        _place(buf, _stereo(_pluck(_midi_to_hz(chord[2] + 12), 1.4, bright=0.14, decay=2.4) * 0.14, -0.18), t0 + 1.0 * beat)
        _place(buf, _stereo(_pluck(_midi_to_hz(chord[1] + 12), 1.2, bright=0.14, decay=2.6) * 0.12, 0.18), t0 + 3.0 * beat)
    return _lowpass(_soft_reverb(buf, mix=0.32), 1950.0)


def make_bgm_triumph() -> np.ndarray:
    # 8 bars at 116 BPM (~16.6s) bright heroic major horn/pad + light snare march in F major
    bpm = 116.0
    beat = 60.0 / bpm
    total_s = 32 * beat
    buf = np.zeros((int(SR * total_s), 2), dtype=np.float64)
    prog = [
        (41, [53, 57, 60, 65]),  # F
        (48, [55, 60, 64, 67]),  # C
        (46, [53, 58, 62, 65]),  # Bb
        (48, [55, 60, 64, 67]),  # C
    ]
    rng = np.random.default_rng(703)
    for bar in range(8):
        bm, chord = prog[bar % 4]
        t0 = bar * 4 * beat
        _place(buf, _stereo(_warm_pad_chord([_midi_to_hz(m) for m in chord], 4 * beat) * 0.28, 0.0), t0)
        for b_off in (0.0, 2.0):
            _place(buf, _stereo(_soft_bass(_midi_to_hz(bm), beat * 1.3) * 0.30, 0.0), t0 + b_off * beat)
            _place(buf, _stereo(_kick(0.16) * 0.28, 0.0), t0 + b_off * beat)
        # Uplifting horn/bell motif
        for idx, offset in enumerate([0.0, 0.75, 1.5, 2.5]):
            nm = chord[idx % len(chord)] + 12
            _place(buf, _stereo(_pluck(_midi_to_hz(nm), 0.45, bright=0.32, decay=4.5) * 0.16, -0.2 + idx * 0.13), t0 + offset * beat)
        for s in (1.0, 3.0):
            _place(buf, _stereo(_shaker(rng, 0.05) * 0.05, 0.25 if s == 1.0 else -0.25), t0 + s * beat)
    return _lowpass(_soft_reverb(buf, mix=0.24), 2500.0)


def make_bgm_jazz_noir() -> np.ndarray:
    # 12 bars at 108 BPM (~26.7s) swung walking bass + warm muted Rhodes chords in D minor 7
    bpm = 108.0
    beat = 60.0 / bpm
    total_s = 48 * beat
    buf = np.zeros((int(SR * total_s), 2), dtype=np.float64)
    walks = [
        [38, 41, 43, 45],  # Dm7
        [43, 46, 48, 50],  # Gm7
        [48, 47, 45, 43],  # C9
        [45, 44, 43, 41],  # A7alt
    ]
    chords = [
        [53, 57, 60, 64],  # Dm9
        [55, 58, 62, 65],  # Gm7
        [55, 58, 62, 64],  # C9
        [52, 55, 58, 61],  # A7b9
    ]
    rng = np.random.default_rng(704)
    for bar in range(12):
        w = walks[bar % 4]
        ch = chords[bar % 4]
        t0 = bar * 4 * beat
        for b, note in enumerate(w):
            _place(buf, _stereo(_soft_bass(_midi_to_hz(note), beat * 0.92) * 0.34, -0.08), t0 + b * beat)
        # Swung muted Rhodes comping on beats 0 and 2.66
        for comp_off, dur_m in [(0.0, 1.5), (2.66, 1.1)]:
            freqs = [_midi_to_hz(m) for m in ch]
            _place(buf, _stereo(_warm_pad_chord(freqs, dur_m * beat) * 0.24, 0.14), t0 + comp_off * beat)
        # Light jazz ride/brush swing pattern
        for r_off, amp in [(0.0, 0.032), (1.0, 0.038), (1.66, 0.026), (2.0, 0.032), (3.0, 0.038), (3.66, 0.026)]:
            _place(buf, _stereo(_shaker(rng, 0.045) * amp, 0.30), t0 + r_off * beat)
    return _lowpass(_soft_reverb(buf, mix=0.24), 2350.0)


AUDIO_SPECS: list[tuple[str, str, str | None, list[str], str, Callable[[], np.ndarray], float]] = [
    ("pop", "sfx", None, ["ui", "enter", "bubble"], "Crisp upward bubble pop for element entrances.", make_pop, 0.78),
    ("whoosh", "sfx", None, ["transition", "slide", "air"], "Filtered air/paper whoosh for scene wipes and slides.", make_whoosh, 0.75),
    ("scribble", "sfx", None, ["draw", "marker", "sketch"], "Three-stroke marker scribble on paper.", make_scribble, 0.65),
    ("thud", "sfx", None, ["stamp", "impact", "punch"], "Punchy low-end stamp thud for emphasis.", make_thud, 0.85),
    ("ding", "sfx", None, ["tip", "highlight", "chime"], "Warm bell chime for key callouts and wins.", make_ding, 0.72),
    ("error", "sfx", None, ["wrong", "fail", "comedy"], "Comical two-note descending buzz for wrong twists.", make_error, 0.72),
    ("page_turn", "sfx", None, ["transition", "chapter", "paper"], "Crisp papery page flip for chapter transitions.", make_page_turn, 0.72),
    ("trumpet", "sfx", None, ["fanfare", "royal", "napoleon"], "Short comical brass fanfare flourish.", make_trumpet, 0.72),
    ("drumroll", "sfx", None, ["suspense", "chapter", "reveal"], "Taut accelerating snare drumroll for reveals.", make_drumroll, 0.78),
    ("typewriter", "sfx", None, ["newspaper", "dossier", "text", "typing"], "Retro mechanical typewriter burst with carriage bell.", make_typewriter, 0.72),
    ("stamp_slam", "sfx", None, ["stamp", "classified", "dossier", "impact"], "Heavy wooden ink-stamp slam for headlines and dossiers.", make_stamp_slam, 0.82),
    ("camera_shutter", "sfx", None, ["photo", "flash", "archive", "newspaper"], "Vintage mechanical camera shutter click and flash.", make_camera_shutter, 0.74),
    ("record_scratch", "sfx", None, ["twist", "comedy", "meme", "stop"], "Comedic vinyl record scratch for abrupt twists.", make_record_scratch, 0.74),
    ("clock_tick", "sfx", None, ["time", "timeline", "countdown", "suspense"], "Antique pocket-watch tick-tock double beat.", make_clock_tick, 0.70),
    ("cash_register", "sfx", None, ["money", "economy", "finance", "stat"], "Mechanical drawer click with dual cha-ching coin bell.", make_cash_register, 0.74),
    ("cannon_boom", "sfx", None, ["battle", "war", "explosion", "history"], "Muffled historical cannon boom with deep rumble.", make_cannon_boom, 0.84),
    ("swoosh_fast", "sfx", None, ["transition", "whip", "map", "route"], "Snappy whip-pan swoosh for fast cuts and routes.", make_swoosh_fast, 0.72),
    ("chime_reveal", "sfx", None, ["quote", "insight", "magic", "reveal"], "Warm rising harp/celesta arpeggio for quotes and reveals.", make_chime_reveal, 0.72),
    ("curious_pizzicato_01", "bgm", "curious", ["loop", "pizzicato", "explainer", "history"], "Upbeat curious plucked loop for hooks and setup.", make_bgm_curious, 0.65),
    ("intense_march_01", "bgm", "intense", ["loop", "tension", "march", "battle"], "Driving low-end marching pulse for conflict and stakes.", make_bgm_intense, 0.65),
    ("sarcastic_quirky_01", "bgm", "sarcastic", ["loop", "quirky", "comedy", "irony"], "Cheeky syncopated bounce for ironic twists.", make_bgm_sarcastic, 0.65),
    ("relief_warm_01", "bgm", "relief", ["loop", "warm", "outro", "resolve"], "Warm electric-piano chord progression for payoffs and outros.", make_bgm_relief, 0.62),
    ("baroque_harpsichord_01", "bgm", "baroque", ["loop", "harpsichord", "europe", "1800s"], "Lively baroque harpsichord and pizzicato loop for royal history.", make_bgm_baroque, 0.62),
    ("epic_tension_01", "bgm", "epic", ["loop", "epic", "empire", "intro"], "Stately low strings and timpani pulse for dramatic openings.", make_bgm_epic, 0.64),
    ("mystery_detective_01", "bgm", "mystery", ["loop", "mystery", "intrigue", "dossier"], "Sneaky minor pizzicato bass and soft vibraphone for intrigue.", make_bgm_mystery, 0.64),
    ("somber_strings_01", "bgm", "somber", ["loop", "somber", "tragedy", "defeat"], "Reflective minor cello pad and sparse piano for serious moments.", make_bgm_somber, 0.62),
    ("triumph_brass_01", "bgm", "triumph", ["loop", "triumph", "victory", "discovery"], "Uplifting major horn/bell march for breakthroughs and wins.", make_bgm_triumph, 0.64),
    ("jazz_noir_01", "bgm", "jazz_noir", ["loop", "jazz", "noir", "1920s", "finance"], "Swung walking bass and muted Rhodes for modern-era tales.", make_bgm_jazz_noir, 0.62),
]


def _wav_duration_ms(path: Path) -> int:
    with wave.open(str(path), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
    return int(round(frames / rate * 1000))


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize persistent local SFX/BGM library.")
    parser.add_argument("--force", action="store_true", help="Regenerate existing WAV files.")
    parser.add_argument("--sfx-only", action="store_true", help="Only generate/regenerate SFX (leave upgraded real BGM untouched).")
    args = parser.parse_args()

    CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, dict] = {}
    if CATALOG_PATH.exists():
        data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        for entry in data.get("assets", []):
            existing[entry["id"]] = entry

    generated = 0
    skipped = 0
    for asset_id, kind, mood, tags, desc, builder, peak in AUDIO_SPECS:
        if args.sfx_only and kind != "sfx":
            continue
        target_dir = SFX_DIR if kind == "sfx" else BGM_DIR
        wav_path = target_dir / f"{asset_id}.wav"
        rel_path = wav_path.relative_to(ROOT).as_posix()
        if wav_path.exists() and not args.force:
            duration_ms = _wav_duration_ms(wav_path)
            skipped += 1
        else:
            audio = builder()
            if kind == "sfx":
                audio = _organic_sfx_polish(audio, lpf_hz=3200.0, fade_in_ms=8.0, fade_out_ms=35.0, reverb_mix=0.20)
                peak = min(peak, 0.58)
            duration_ms = _write_wav(wav_path, audio, peak=peak)
            generated += 1

        if asset_id not in existing or args.force:
            existing[asset_id] = {
                "id": asset_id,
                "kind": kind,
                "mood": mood,
                "tags": tags,
                "duration_ms": duration_ms,
                "file": rel_path,
                "license": "original-synthesized-cc0",
                "desc": desc,
            }
        else:
            existing[asset_id]["duration_ms"] = duration_ms
            existing[asset_id]["file"] = rel_path

    assets_list = sorted(existing.values(), key=lambda x: (x["kind"], x["id"]))
    CATALOG_PATH.write_text(
        json.dumps({"version": 2, "assets": assets_list}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Audio library ready: generated={generated}, skipped={skipped}, total_catalog={len(assets_list)}")


if __name__ == "__main__":
    main()
