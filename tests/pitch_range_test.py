
import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.pitch.pitch_detection import detect_pitch

SAMPLE_RATE = 44100
DURATION = 1.0

TEST_FREQUENCIES = [
    130.81,
    146.83,
    164.81,
    174.61,
    196.00,
    220.00,
    246.94,
    261.63,
    293.66,
    329.63
]

time_axis = np.arange(
    int(SAMPLE_RATE * DURATION)
) / SAMPLE_RATE

print("\n===================================")
print(" MELODYMATE AI - PITCH RANGE TEST")
print("===================================")

passed = 0

for expected in TEST_FREQUENCIES:

    # Simulate a voice-like signal with harmonics.
    audio = (
        0.6 * np.sin(2 * np.pi * expected * time_axis)
        + 0.25 * np.sin(2 * np.pi * 2 * expected * time_axis)
        + 0.10 * np.sin(2 * np.pi * 3 * expected * time_axis)
    )

    # Add small background noise.
    noise = np.random.normal(
        0,
        0.005,
        len(audio)
    )

    audio = (audio + noise).astype(np.float32)

    detected = detect_pitch(audio)

    if detected is None:

        print(
            f"Expected: {expected:.2f} Hz | "
            "Detection failed"
        )
        continue

    error = abs(detected - expected)
    error_percent = (error / expected) * 100

    if error_percent <= 2.0:
        status = "PASS"
        passed += 1
    else:
        status = "FAIL"

    print(
        f"Expected: {expected:.2f} Hz | "
        f"Detected: {detected:.2f} Hz | "
        f"Error: {error_percent:.2f}% | "
        f"{status}"
    )

print("\n========== SUMMARY ==========")
print("Total tests:", len(TEST_FREQUENCIES))
print("Passed:", passed)
print("Failed:", len(TEST_FREQUENCIES) - passed)
print("=============================")

