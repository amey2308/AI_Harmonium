
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.music.midi_mapper import SwaraToMidi

print("\n======================================")
print("       MELODYMATE AI")
print("       SWARA TO MIDI TEST")
print("======================================\n")

# Assume singer's Sa is C4 (MIDI 60)
mapper = SwaraToMidi(sa_midi_note=60)

test_notes = [
    ("Sa", 0, 60),
    ("Komal Re", 1, 61),
    ("Shuddha Re", 2, 62),
    ("Komal Ga", 3, 63),
    ("Shuddha Ga", 4, 64),
    ("Shuddha Ma", 5, 65),
    ("Tivra Ma", 6, 66),
    ("Pa", 7, 67),
    ("Komal Dha", 8, 68),
    ("Shuddha Dha", 9, 69),
    ("Komal Ni", 10, 70),
    ("Shuddha Ni", 11, 71)
]

passed = 0

for swara, semitones, expected in test_notes:

    swara_result = {
        "swara": swara,
        "octave": 0,
        "semitones_from_sa": semitones
    }

    result = mapper.convert(swara_result)

    actual = result["midi_note"]

    if actual == expected:
        passed += 1
        status = "PASS"
    else:
        status = "FAIL"

    print(
        f"{swara:15} | MIDI: {actual:3} | "
        f"Expected: {expected:3} | {status}"
    )

print("\n======================================")
print(f"TEST RESULT: {passed}/12 PASSED")

if passed == 12:
    print("STATUS: PASS")
else:
    print("STATUS: CHECK MAPPING")

print("======================================")
