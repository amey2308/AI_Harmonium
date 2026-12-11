
import sys
from pathlib import Path

import numpy as np

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.pitch.sa_detection import AutomaticSaDetector


# ==========================================
# MELODYMATE AI - AUTOMATIC SA TEST
# ==========================================

print("\n====================================")
print("     MELODYMATE AI")
print("     AUTOMATIC SA DETECTION TEST")
print("====================================\n")

detector = AutomaticSaDetector()

# Simulate singer sustaining Sa at approximately C3
expected_sa = 130.81

# Generate 30 slightly varying pitch readings
np.random.seed(42)

for i in range(30):
    frequency = expected_sa + np.random.normal(0, 0.3)
    detector.add_pitch(frequency)

# Detect Sa
result = detector.detect_sa()

if result is not None:

    print("SA DETECTED SUCCESSFULLY")
    print("------------------------------------")

    print(f"Expected Sa       : {expected_sa:.2f} Hz")
    print(f"Detected Sa       : {result['sa_frequency']:.2f} Hz")
    print(f"MIDI Note         : {result['midi_note']}")
    print(f"Reference Frequency: {result['reference_frequency']:.2f} Hz")
    print(f"Confidence        : {result['confidence']:.2f}%")
    print(f"Samples Used      : {result['samples_used']}")
    print(f"Total Samples     : {result['total_samples']}")

    error = abs(result["sa_frequency"] - expected_sa)

    print(f"\nFrequency Error   : {error:.2f} Hz")

    if error <= 2:
        print("TEST STATUS       : PASS")
    else:
        print("TEST STATUS       : CHECK ACCURACY")

else:
    print("Sa could not be detected.")

print("\n====================================")
print("       TEST COMPLETED")
print("====================================")
