
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.pitch.sa_detection import AutomaticSaDetector

detector = AutomaticSaDetector()

test_frequencies = [
    130.8, 131.1, 130.5, 131.2,
    130.9, 131.0, 130.7, 131.3,
    130.6, 131.1, 130.8, 131.0
]

for frequency in test_frequencies:
    detector.add_pitch(frequency)

result = detector.detect_sa()

print("Automatic Sa Detection Result:")
print("Sa Frequency:", round(result["sa_frequency"], 2), "Hz")
print("MIDI Note:", result["midi_note"])
print("Confidence:", round(result["confidence"] * 100, 2), "%")
