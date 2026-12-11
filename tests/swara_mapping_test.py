
import sys
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.music.swara_mapping import SwaraMapper


# ==========================================
# MELODYMATE AI - SWARA MAPPING TEST
# ==========================================

print("\n======================================")
print("       MELODYMATE AI")
print("       SWARA MAPPING TEST")
print("======================================\n")

# Singer's Sa frequency
SA_FREQUENCY = 130.81

mapper = SwaraMapper(SA_FREQUENCY)

# Expected 12 Swara positions
expected_swaras = [
    "Sa",
    "Komal Re",
    "Shuddha Re",
    "Komal Ga",
    "Shuddha Ga",
    "Shuddha Ma",
    "Tivra Ma",
    "Pa",
    "Komal Dha",
    "Shuddha Dha",
    "Komal Ni",
    "Shuddha Ni"
]

passed = 0
total = len(expected_swaras)

# ==========================================
# TEST EACH SWARA
# ==========================================

for swara in expected_swaras:

    # Generate frequency for the expected Swara
    frequency = mapper.get_swara_frequency(swara)

    # Detect Swara from generated frequency
    result = mapper.frequency_to_swara(frequency)

    print(f"Expected Swara : {swara}")
    print(f"Input Frequency: {frequency} Hz")

    if result is not None:

        print(f"Detected Swara : {result['swara']}")
        print(f"Octave         : {result['octave']}")

        if result["swara"] == swara:
            print("Status         : PASS")
            passed += 1
        else:
            print("Status         : FAIL")

    else:
        print("Status         : FAIL - No detection")

    print("--------------------------------------")


# ==========================================
# FINAL SUMMARY
# ==========================================

failed = total - passed
accuracy = (passed / total) * 100

print("\n======================================")
print("             TEST SUMMARY")
print("======================================")

print(f"Total Tests : {total}")
print(f"Passed      : {passed}")
print(f"Failed      : {failed}")
print(f"Pass Rate   : {accuracy:.2f}%")

print("======================================")
print("       SWARA TEST COMPLETED")
print("======================================")

import sys
from pathlib import Path

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.music.swara_mapping import SwaraMapper


# ==========================================
# MELODYMATE AI - SWARA MAPPING TEST
# ==========================================

print("\n======================================")
print("       MELODY MATE AI")
print("       SWARA MAPPING TEST")
print("======================================\n")


# Singer's Sa frequency
SA_FREQUENCY = 130.81

mapper = SwaraMapper(SA_FREQUENCY)


# Expected 12 Swara positions
expected_swaras = [
    "Sa",
    "Komal Re",
    "Shuddha Re",
    "Komal Ga",
    "Shuddha Ga",
    "Shuddha Ma",
    "Tivra Ma",
    "Pa",
    "Komal Dha",
    "Shuddha Dha",
    "Komal Ni",
    "Shuddha Ni"
]


passed = 0
total = len(expected_swaras)


# ==========================================
# TEST EACH SWARA - MADHYA SAPTAK
# ==========================================

print("\n========== MADHYA SAPTAK ==========\n")

for swara in expected_swaras:

    # Generate frequency for expected Swara
    frequency = mapper.get_swara_frequency(swara, octave=0)

    # Detect Swara from generated frequency
    result = mapper.frequency_to_swara(frequency)

    print(f"Expected Swara : {swara}")
    print(f"Input Frequency: {frequency} Hz")

    if result is not None:

        print(f"Detected Swara : {result['swara']}")
        print(f"Detected Octave: {result['octave']}")

        if "saptak" in result:
            print(f"Detected Saptak: {result['saptak']}")

        if (
            result["swara"] == swara
            and result["octave"] == 0
        ):
            print("Status         : PASS")
            passed += 1
        else:
            print("Status         : FAIL")

    else:
        print("Status         : FAIL - No detection")

    print("--------------------------------------")


# ==========================================
# TEST THREE SAPTAKS
# ==========================================

print("\n========== THREE SAPTAK TEST ==========\n")

saptak_tests = [
    ("Mandra", -1),
    ("Madhya", 0),
    ("Taar", 1)
]

saptak_passed = 0
saptak_total = 0

for saptak_name, octave in saptak_tests:

    print(f"\nTesting {saptak_name} Saptak")

    for swara in expected_swaras:

        frequency = mapper.get_swara_frequency(
            swara,
            octave=octave
        )

        result = mapper.frequency_to_swara(frequency)

        saptak_total += 1

        if (
            result is not None
            and result["swara"] == swara
            and result["octave"] == octave
        ):
            print(f"{swara:15} : PASS")
            saptak_passed += 1
        else:
            print(f"{swara:15} : FAIL")


# ==========================================
# FINAL SUMMARY
# ==========================================

failed = total - passed
accuracy = (passed / total) * 100

saptak_failed = saptak_total - saptak_passed
saptak_accuracy = (saptak_passed / saptak_total) * 100


print("\n======================================")
print("             TEST SUMMARY")
print("======================================")

print("\n12 SWARA TEST")
print(f"Total Tests : {total}")
print(f"Passed      : {passed}")
print(f"Failed      : {failed}")
print(f"Pass Rate   : {accuracy:.2f}%")

print("\nTHREE SAPTAK TEST")
print(f"Total Tests : {saptak_total}")
print(f"Passed      : {saptak_passed}")
print(f"Failed      : {saptak_failed}")
print(f"Pass Rate   : {saptak_accuracy:.2f}%")

print("\n======================================")
print("       SWARA TEST COMPLETED")
print("======================================")
