
import sys
from pathlib import Path
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.harmonium.harmonium_player import HarmoniumPlayer


print("\n======================================")
print("       MELODYMATE AI")
print("       HARMONIUM PLAYBACK TEST")
print("======================================")

player = None

try:
    player = HarmoniumPlayer()

    print("\nPlaying C4 for 2 seconds...")

    player.play_note(60, velocity=100)

    time.sleep(2)

    player.stop_note()

    print("\nPlayback test completed!")

except Exception as error:
    print("\nERROR:", error)

finally:
    if player is not None:
        player.close()
