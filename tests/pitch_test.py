
print("STEP 1: Test file started")

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

print("STEP 2: Project path loaded")

import numpy as np
print("STEP 3: NumPy imported")

import librosa
print("STEP 4: Librosa imported")

from src.pitch.pitch_detection import detect_pitch
print("STEP 5: Pitch detection imported")

SAMPLE_RATE = 44100
expected_frequency = 261.63

time_values = np.arange(4410) / SAMPLE_RATE

audio = 0.5 * np.sin(
    2 * np.pi * expected_frequency * time_values
)

print("STEP 6: Generated test audio")

result = detect_pitch(audio)

print("STEP 7: Pitch detection result:", result)

if result is not None:
    print("SUCCESS: Pitch detected!")
else:
    print("Pitch not detected.")
