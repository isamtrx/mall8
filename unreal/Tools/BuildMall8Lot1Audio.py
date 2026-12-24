"""Generate original mono 48 kHz PCM for the Mall8 Windows production slice."""

import argparse
from array import array
import hashlib
import json
from math import cos, exp, hypot, log10, pi, sin, sqrt
from pathlib import Path
import random
import sys
import wave


RATE = 48_000
TAU = 2 * pi
DESTINATION = Path(__file__).resolve().parents[1] / "SourceArt" / "Audio" / "Production"


def noise(count, seed):
    rng = random.Random(seed)
    return [rng.uniform(-1.0, 1.0) for _ in range(count)]


def lowpass_periodic(values, cutoff):
    """Solve the filter's initial state so the block is an exact periodic solution."""
    pole = exp(-TAU * cutoff / RATE)
    gain = 1.0 - pole
    state = 0.0
    for value in values:
        state = state * pole + value * gain
    state /= 1.0 - pole ** len(values)
    result = []
    for value in values:
        state = state * pole + value * gain
        result.append(state)
    return result


def noise_band(values, low, high):
    lo = lowpass_periodic(values, low)
    hi = lowpass_periodic(values, high)
    return [a - b for a, b in zip(hi, lo)]


def motor():
    step_period = hypot(560, 320) / (18 * 50)
    count = round(RATE * step_period * 16)
    duration = count / RATE
    raw = noise(count, 8118)
    body = noise_band(raw, 45, 205)
    friction = noise_band(raw, 420, 1050)
    gear = (round(49.8 * duration), round(99.6 * duration), round(149.4 * duration))
    samples = []
    for index, (rumble, brush) in enumerate(zip(body, friction)):
        turn = index / count
        tooth = (turn * 16 + 0.36) % 1.0
        tick = (1 - exp(-tooth * 430)) * exp(-tooth * 74)
        tick *= 0.09 * brush + 0.030 * sin(TAU * tooth * 235 * step_period)
        load = 0.96 + 0.04 * cos(TAU * turn * 3)
        tone = (0.047 * sin(TAU * turn * gear[0] + 0.65)
                + 0.020 * sin(TAU * turn * gear[1] + 1.3)
                + 0.006 * sin(TAU * turn * gear[2] + 0.2))
        samples.append(load * (0.54 * rumble + 0.14 * brush + tone + tick))
    return samples


def ventilation():
    count = RATE * 16
    raw = noise(count, 8066)
    body = noise_band(raw, 85, 380)
    air = noise_band(raw, 330, 1600)
    samples = []
    for index, (pressure, texture) in enumerate(zip(body, air)):
        turn = index / count
        envelope = 0.94 + 0.040 * sin(TAU * turn * 5) + 0.020 * cos(TAU * turn * 11)
        blade = 0.009 * sin(TAU * turn * 784 + 0.25) + 0.005 * sin(TAU * turn * 1568 + 0.8)
        samples.append(envelope * (0.51 * pressure + 0.40 * texture + blade))
    return samples


def footstep(surface, index):
    rng = random.Random((2100 if surface == "Dalle" else 4500) + index)
    stone = surface == "Dalle"
    count = round(RATE * (rng.uniform(0.23, 0.31) if stone else rng.uniform(0.17, 0.23)))
    raw = [rng.uniform(-1.0, 1.0) for _ in range(count)]
    available = noise_band(raw, 95 if stone else 250, 2100 if stone else 3900)
    fundamental = rng.uniform(133, 186) if stone else rng.uniform(340, 450)
    skid = rng.uniform(0.036, 0.058)
    samples = []
    for i, rough in enumerate(available):
        t = i / RATE
        attack = min(1.0, t / 0.003)
        impact = attack * exp(-t * (46 if stone else 74))
        body = sin(TAU * fundamental * t) + 0.28 * sin(TAU * fundamental * 1.83 * t)
        toe = max(t - skid, 0.0)
        secondary = min(1.0, toe / 0.008) * exp(-toe * (57 if stone else 85))
        tail = min(1.0, (count - 1 - i) / (RATE * 0.023))
        samples.append(tail * (impact * (0.67 * rough + 0.30 * body) + secondary * 0.21 * rough))
    return samples


def encode(samples, peak_db):
    mean = sum(samples) / len(samples)
    # Subtract DC from loops without adding a step at the ends of one-shot sounds.
    if samples[0] != 0.0 or samples[-1] != 0.0:
        samples = [value - mean for value in samples]
    peak = max(abs(value) for value in samples)
    scale = 32767 * 10 ** (peak_db / 20) / peak
    return array("h", (round(value * scale) for value in samples))


def pcm_bytes(data):
    if sys.byteorder == "little":
        return data.tobytes()
    little = array("h", data)
    little.byteswap()
    return little.tobytes()


def from_pcm(raw):
    data = array("h")
    data.frombytes(raw)
    if sys.byteorder != "little":
        data.byteswap()
    return data


def write_wav(path, data):
    temporary = path.with_suffix(".wav.tmp")
    with wave.open(str(temporary), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        stream.writeframes(pcm_bytes(data))
    temporary.replace(path)


def inspect(path, *, looping):
    with wave.open(str(path), "rb") as stream:
        assert (stream.getnchannels(), stream.getsampwidth(), stream.getframerate()) == (1, 2, RATE), path
        data = from_pcm(stream.readframes(stream.getnframes()))
    peak = max(abs(value) for value in data)
    rms = sqrt(sum(value * value for value in data) / len(data))
    peak_db = 20 * log10(peak / 32767)
    assert -21 < peak_db < -8, (path, peak_db)
    seam = abs(data[0] - data[-1])
    adjacent = sorted(abs(b - a) for a, b in zip(data, data[1:]))
    p99 = adjacent[round(0.99 * (len(adjacent) - 1))]
    if looping:
        assert len(data) >= RATE * 8 and seam <= p99, (path, seam, p99)
    else:
        assert data[0] == data[-1] == 0, path
    return {
        "file": path.name, "sample_rate_hz": RATE, "channels": 1, "pcm_bits": 16, "frames": len(data),
        "duration_s": round(len(data) / RATE, 6), "peak_dbfs": round(peak_db, 3),
        "rms_dbfs": round(20 * log10(rms / 32767), 3),
        "seam_step_pcm": seam, "interior_step_p99_pcm": p99,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def create(destination, *, verify_only):
    definitions = (
        ("Escalator_Moteur_Loop", True, -14.0, motor),
        ("Ventilation_Plafond_Loop", True, -17.5, ventilation),
        *(
            (f"Pas_{surface}_{index:02}", False, -10.0,
             lambda surface=surface, index=index: footstep(surface, index))
            for surface in ("Dalle", "Peigne") for index in range(1, 5)
        ),
    )
    if not verify_only:
        destination.mkdir(parents=True, exist_ok=True)
    evidence = []
    for name, looping, peak, synthesize in definitions:
        path = destination / (name + ".wav")
        if not verify_only:
            write_wav(path, encode(synthesize(), peak))
        evidence.append(inspect(path, looping=looping))
    result = {"source": "MALL8 original deterministic synthesis", "audio": evidence}
    report = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if not verify_only:
        (destination / "QA_Audio.json").write_text(report, encoding="utf-8")
    print(report, end="")


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--output", type=Path, default=DESTINATION)
    options.add_argument("--verify-only", action="store_true", help="Audit the existing WAV files without writing")
    args = options.parse_args()
    create(args.output, verify_only=args.verify_only)
