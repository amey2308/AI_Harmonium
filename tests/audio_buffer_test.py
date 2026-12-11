
import sys
from pathlib import Path

# Add project root to Python import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
from src.audio.audio_buffer import AudioBuffer


SAMPLE_RATE = 44100
BLOCK_SIZE = 512
BUFFER_SIZE = 4096


def run_tests():

    audio_buffer = AudioBuffer(BUFFER_SIZE)

    print("\n====================================")
    print(" MELODYMATE AI - AUDIO BUFFER TEST")
    print("====================================\n")

    # TEST 1: Add microphone-sized audio blocks.
    print("TEST 1: Adding audio blocks")

    for i in range(10):
        block = np.full(
            BLOCK_SIZE,
            i + 1,
            dtype=np.float32
        )
        audio_buffer.add_samples(block)

    print("PASS: Audio blocks added successfully")

    # TEST 2: Check full buffer size.
    print("\nTEST 2: Checking buffer size")

    audio = audio_buffer.get_latest()

    if audio is not None and len(audio) == BUFFER_SIZE:
        print("PASS: Buffer contains 4096 samples")
    else:
        print("FAIL: Incorrect buffer size")
        return

    # TEST 3: Check chronological sample order.
    print("\nTEST 3: Checking sample order")

    expected = np.concatenate([
        np.full(
            BLOCK_SIZE,
            i + 1,
            dtype=np.float32
        )
        for i in range(2, 10)
    ])

    if np.array_equal(audio, expected):
        print("PASS: Samples are in correct order")
    else:
        print("FAIL: Sample order incorrect")
        return

    # TEST 4: Check partial window.
    print("\nTEST 4: Checking partial window")

    latest = audio_buffer.get_latest(2048)

    if latest is not None and len(latest) == 2048:
        print("PASS: 2048-sample window returned")
    else:
        print("FAIL: Partial window error")
        return

    # TEST 5: Check latest samples.
    print("\nTEST 5: Checking newest audio")

    # Check that the newest 512 samples belong to block 10.
    if np.all(latest[-BLOCK_SIZE:] == 10):
      print("PASS: Latest audio samples are correct")
    else:
      print("FAIL: Latest samples incorrect")
    return
    # TEST 6: Check buffer clearing.
    print("\nTEST 6: Checking buffer reset")

    audio_buffer.clear()

    if audio_buffer.get_latest() is None:
        print("PASS: Buffer cleared successfully")
    else:
        print("FAIL: Buffer reset error")
        return

    # Display buffer information.
    duration_ms = (
        BUFFER_SIZE / SAMPLE_RATE
    ) * 1000

    print("\n====================================")
    print(" ALL TESTS PASSED")
    print("====================================")

    print("Sample Rate:", SAMPLE_RATE, "Hz")
    print("Block Size:", BLOCK_SIZE, "samples")
    print("Buffer Size:", BUFFER_SIZE, "samples")
    print("Buffer Duration:", round(duration_ms, 2), "ms")

    print("\nAudio buffer test completed.")


if __name__ == "__main__":
    run_tests()
