
import sys
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.pitch.pitch_detection import detect_pitch


SAMPLE_RATE = 44100
TEST_FREQUENCY = 220.0
DURATION = 1.0

print("\n================================")
print(" MELODYMATE AI - PITCH ACCURACY")
print("================================")

time_axis = np.arange(
    int(SAMPLE_RATE * DURATION)
) / SAMPLE_RATE

# Generate a clean 220 Hz test signal.
audio = 0.5 * np.sin(
    2 * np.pi * TEST_FREQUENCY * time_axis
)

results = []

for i in range(10):

    detected = detect_pitch(audio)

    if detected is not None:

        error = abs(detected - TEST_FREQUENCY)

        results.append(detected)

        print(
            f"Test {i + 1}: "
            f"Expected = {TEST_FREQUENCY:.2f} Hz | "
            f"Detected = {detected:.2f} Hz | "
            f"Error = {error:.2f} Hz"
        )

    else:

        print(f"Test {i + 1}: No pitch detected")


if results:

    average = float(np.mean(results))
    max_error = float(
        np.max(np.abs(np.array(results) - TEST_FREQUENCY))
    )

    print("\n========== SUMMARY ==========")
    print("Expected Frequency:", TEST_FREQUENCY, "Hz")
    print("Average Frequency:", round(average, 2), "Hz")
    print("Maximum Error:", round(max_error, 2), "Hz")

else:

    print("\nNo valid pitch readings.")

print("=============================")
