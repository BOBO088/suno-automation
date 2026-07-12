#!/usr/bin/env python3
"""
chord-bpm-key-analyzer
Analyze audio for BPM, musical key, chord progression, energy curve.
Dependencies: ffmpeg, ffprobe, numpy, scipy. No librosa/essentia.
"""

import argparse
import json
import re
import subprocess
import sys
import wave
import os
import struct
import math
from pathlib import Path

import numpy as np
from scipy.signal import find_peaks
from scipy.fft import rfft, rfftfreq


# ---------- 24 Krumhansl-Schmuckler key profiles (C, C#, D, ... B) ----------
# Major profile: C major (C=1.0, C#=0, D=0.788, ...)
MAJOR_PROFILE = np.array(
    [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
)
MINOR_PROFILE = np.array(
    [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]
)

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
KEY_NAMES_MAJOR = [f"{n} major" for n in NOTE_NAMES]
KEY_NAMES_MINOR = [f"{n} minor" for n in NOTE_NAMES]


# ---------- Chord templates (12 root notes × 2 qualities) ----------
# Major triad: root + 4 semitones + 7 semitones
# Minor triad: root + 3 semitones + 7 semitones
def build_chord_templates():
    templates = {}
    for i, name in enumerate(NOTE_NAMES):
        major = np.zeros(12)
        minor = np.zeros(12)
        major[i] = 1.0
        major[(i + 4) % 12] = 0.7
        major[(i + 7) % 12] = 0.8
        minor[i] = 1.0
        minor[(i + 3) % 12] = 0.7
        minor[(i + 7) % 12] = 0.8
        templates[f"{name}"] = major
        templates[f"{name}m"] = minor
    return templates


CHORD_TEMPLATES = build_chord_templates()


# ---------- 1. Load audio to mono float32 via ffmpeg + wave ----------
def load_audio_mono(audio_path, target_sr=22050):
    """Decode audio to mono float32 in [-1, 1] using ffmpeg to a temp wav."""
    tmp_wav = f"/tmp/_analyzer_{os.getpid()}.wav"
    cmd = [
        "ffmpeg", "-y", "-i", audio_path,
        "-ar", str(target_sr), "-ac", "1", "-sample_fmt", "s16",
        tmp_wav,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg decode failed: {res.stderr[-500:]}")

    with wave.open(tmp_wav, "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        raw = w.readframes(n)

    os.unlink(tmp_wav)
    samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    return samples, sr


# ---------- 2. BPM via onset envelope + autocorrelation ----------
def detect_bpm(samples, sr, bpm_min=60.0, bpm_max=180.0):
    # Onset envelope via short-time energy derivative
    hop = 512
    win = 1024
    n = len(samples)
    n_frames = max(1, (n - win) // hop)
    energy = np.empty(n_frames, dtype=np.float32)
    for i in range(n_frames):
        s = i * hop
        e = s + win
        energy[i] = float(np.sum(samples[s:e] ** 2))

    # Onset strength: positive derivative + half-wave rectification
    diff = np.diff(energy)
    onsets = np.maximum(diff, 0)

    # Smooth
    if len(onsets) > 16:
        kernel = np.ones(8) / 8
        onsets = np.convolve(onsets, kernel, mode="same")

    # Autocorrelation
    onsets = onsets - onsets.mean()
    ac = np.correlate(onsets, onsets, mode="full")
    ac = ac[len(ac) // 2:]

    # Lag in frames to lag in seconds
    frame_rate = sr / hop
    min_lag = int(60.0 / bpm_max * frame_rate)
    max_lag = int(60.0 / bpm_min * frame_rate)
    max_lag = min(max_lag, len(ac) - 1)
    min_lag = max(2, min_lag)

    if max_lag <= min_lag:
        return None, 0.0

    seg = ac[min_lag:max_lag]
    if len(seg) == 0:
        return None, 0.0
    peak = int(np.argmax(seg)) + min_lag
    period_s = peak / frame_rate
    bpm = 60.0 / period_s

    # Reflect into musical 70-160 range (most common)
    while bpm < 70:
        bpm *= 2
    while bpm > 160:
        bpm /= 2

    confidence = float(ac[peak] / (ac[0] + 1e-9))
    return round(bpm, 1), round(confidence, 3)


# ---------- 3. Chroma features via FFT magnitude ----------
def chroma_features(samples, sr, frame_size=4096, hop_size=2048):
    # Reference pitch: A4 = 440 Hz, semitone = 2^(1/12)
    # Pitch class index = 12 * log2(f/440) + 9 + 69) mod 12
    n = len(samples)
    n_frames = max(1, (n - frame_size) // hop_size)
    chroma = np.zeros((n_frames, 12), dtype=np.float32)

    # Precompute bin -> pitch class mapping for rFFT bins
    freqs = rfftfreq(frame_size, 1.0 / sr)
    # Pitch class for each bin (NaN if <= 0)
    pc = np.zeros(len(freqs), dtype=np.int32)
    valid = freqs > 32  # ignore sub-bass rumble
    pc[valid] = np.round(12 * np.log2(freqs[valid] / 440.0) + 9).astype(np.int32) % 12

    window = np.hanning(frame_size)
    for i in range(n_frames):
        s = i * hop_size
        e = s + frame_size
        if e > n:
            break
        seg = samples[s:e] * window
        mag = np.abs(rfft(seg))
        for k, p in enumerate(pc):
            if mag[k] > 0 and p >= 0:
                chroma[i, p] += mag[k]
    # Normalize per frame
    sums = chroma.sum(axis=1, keepdims=True)
    sums[sums == 0] = 1.0
    return chroma / sums


# ---------- 4. Key detection via Krumhansl-Schmuckler correlation ----------
def detect_key(chroma_mean):
    # chroma_mean: (12,) average across frames
    scores = []
    for i in range(12):
        # Rotate so that i becomes "tonic"
        rolled = np.roll(chroma_mean, -i)
        # Pearson correlation
        r_major = np.corrcoef(rolled, MAJOR_PROFILE)[0, 1]
        r_minor = np.corrcoef(rolled, MINOR_PROFILE)[0, 1]
        scores.append((r_major, KEY_NAMES_MAJOR[i]))
        scores.append((r_minor, KEY_NAMES_MINOR[i]))
    scores.sort(reverse=True)
    best_score, best_key = scores[0]
    return best_key, round(float(best_score), 3)


# ---------- 5. Chord progression at 4s windows ----------
def detect_chords(chroma, sr, hop_size, win_seconds=4.0):
    n_frames = chroma.shape[0]
    frames_per_win = max(1, int(win_seconds * sr / hop_size))
    n_windows = max(1, n_frames // frames_per_win)

    timeline = []
    for w in range(n_windows):
        s = w * frames_per_win
        e = min(s + frames_per_win, n_frames)
        if e - s < frames_per_win // 2:
            continue
        avg = chroma[s:e].mean(axis=0)
        # Correlate with each chord template
        best = (None, -1.0)
        for name, tmpl in CHORD_TEMPLATES.items():
            r = np.corrcoef(avg, tmpl)[0, 1]
            if r > best[1]:
                best = (name, r)
        t_start = s * hop_size / sr
        t_end = e * hop_size / sr
        timeline.append({
            "start": round(t_start, 2),
            "end": round(t_end, 2),
            "chord": best[0],
            "confidence": round(float(best[1]), 3),
        })
    # Dedupe consecutive duplicates
    deduped = []
    for entry in timeline:
        if not deduped or deduped[-1]["chord"] != entry["chord"]:
            deduped.append(entry)
        else:
            deduped[-1]["end"] = entry["end"]
    return deduped


# ---------- 6. Energy curve via ffmpeg astats ----------
def energy_curve(audio_path, window_s=1.0):
    # Use ffmpeg to dump per-frame RMS via astats metadata
    cmd = [
        "ffmpeg", "-i", audio_path,
        "-af", f"asetnsamples={int(44100*window_s)},astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    levels = []
    for line in res.stderr.splitlines():
        if "RMS_level" in line:
            try:
                v = line.split("=")[1].strip()
                levels.append(float(v))
            except (IndexError, ValueError):
                pass
    return levels


# ---------- 7. LUFS via ffmpeg loudnorm ----------
def loud_stats(audio_path):
    cmd = [
        "ffmpeg", "-i", audio_path,
        "-af", "loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    out = {}
    # Parse all key:value pairs from the trailing JSON block
    fields = {}
    for m in re.finditer(r'"([a-z_]+)"\s*:\s*"([^"]+)"', res.stderr):
        fields[m.group(1)] = m.group(2)
    if "input_i" in fields:
        out["lufs"] = round(float(fields["input_i"]), 2)
        out["dbtp"] = round(float(fields["input_tp"]), 2)
        out["lra"] = round(float(fields["input_lra"]), 2)
    return out


# ---------- 8. Duration ----------
def get_duration(audio_path):
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        audio_path,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return round(float(res.stdout.strip()), 2)
    except ValueError:
        return 0.0


# ---------- Main ----------
def analyze(audio_path, section="full"):
    audio_path = os.path.expanduser(audio_path)
    if not os.path.exists(audio_path):
        raise FileNotFoundError(audio_path)

    duration = get_duration(audio_path)
    samples, sr = load_audio_mono(audio_path, target_sr=22050)

    # Section slicing
    if section != "full" and duration > 0:
        if section == "chorus":
            t0, t1 = duration * 0.5, duration * 0.75
        elif section == "intro":
            t0, t1 = 0.0, duration * 0.15
        else:
            t0, t1 = 0.0, duration
        s0 = int(t0 * sr)
        s1 = int(t1 * sr)
        samples = samples[s0:s1]

    bpm, bpm_conf = detect_bpm(samples, sr)
    hop = 2048
    chroma = chroma_features(samples, sr, frame_size=4096, hop_size=hop)
    chroma_mean = chroma.mean(axis=0)
    key, key_conf = detect_key(chroma_mean)
    chords = detect_chords(chroma, sr, hop, win_seconds=4.0)
    energy = energy_curve(audio_path, window_s=1.0)
    loud = loud_stats(audio_path)

    return {
        "file": os.path.basename(audio_path),
        "duration_s": duration,
        "bpm": bpm,
        "bpm_confidence": bpm_conf,
        "key": key,
        "key_confidence": key_conf,
        "chord_progression": chords[:20],  # cap to first 20
        "energy_curve_1s_db": energy[:60],  # first 60s only
        "loudness": loud,
    }


def main():
    ap = argparse.ArgumentParser(description="Analyze song BPM/key/chords")
    ap.add_argument("audio", help="Path to audio file (wav/mp3/flac/m4a)")
    ap.add_argument("--section", choices=["intro", "chorus", "full"], default="full")
    ap.add_argument("--json-out", help="Write JSON to file in addition to stdout")
    args = ap.parse_args()

    result = analyze(args.audio, args.section)

    if args.json_out:
        with open(args.json_out, "w") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

    # Human-readable to stderr
    print("=" * 60, file=sys.stderr)
    print(f"FILE: {result['file']}", file=sys.stderr)
    print(f"DURATION: {result['duration_s']}s", file=sys.stderr)
    print(f"BPM: {result['bpm']} (conf={result['bpm_confidence']})", file=sys.stderr)
    print(f"KEY: {result['key']} (conf={result['key_confidence']})", file=sys.stderr)
    if result['loudness']:
        l = result['loudness']
        print(f"LOUDNESS: {l.get('lufs')} LUFS / {l.get('dbtp')} dBTP / LRA {l.get('lra')}", file=sys.stderr)
    print(f"CHORDS: {' -> '.join(c['chord'] for c in result['chord_progression'][:10])}", file=sys.stderr)
    print("=" * 60, file=sys.stderr)

    # JSON to stdout
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
