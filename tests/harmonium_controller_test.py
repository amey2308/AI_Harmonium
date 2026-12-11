
import sys
from pathlib import Path
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.harmonium.harmonium_controller import HarmoniumController


print("\n======================================")
print("       MELODYMATE AI")
print("   AUTOMATIC PLAYBACK TEST")
print("======================================")

controller = None

try:

    # Assume singer's Sa is C4
    controller = HarmoniumController(sa_midi_note=60)

    singing_sequence = [
    ("Sa", 0),
    ("Shuddha Re", 2),
    ("Shuddha Ga", 4),
    ("Shuddha Ma", 5),
    ("Pa", 7),
    ("Shuddha Dha", 9),
    ("Komal Dha", 8),
    ("Shuddha Ni", 11),
    ("Sa", 12)
]
    print("\nPlaying simulated Swara sequence...\n")

    for swara, semitones in singing_sequence:

        swara_result = {
            "swara": swara,
            "octave": semitones // 12,
            "semitones_from_sa": semitones
        }

        controller.play_swara(swara_result)

        time.sleep(1)

    controller.stop()

    print("\nAutomatic playback test completed!")

except Exception as error:

    print("\nERROR:", error)

finally:

    if controller is not None:
        controller.close()

