
import sounddevice as sd
import time
import numpy as np
from collections import deque

SAMPLE_RATE = 44100
BLOCK_SIZE = 512
TEST_DURATION = 15

callback_times = deque(maxlen=10000)
callback_errors = 0
total_frames = 0


def audio_callback(indata, frames, time_info, status):
    global callback_errors, total_frames

    start = time.perf_counter()

    if status:
        callback_errors += 1

    audio_level = np.sqrt(np.mean(indata ** 2))
    total_frames += frames

    callback_times.append(
        (time.perf_counter() - start) * 1000
    )


def main():
    print("\nMELODYMATE AI - AUDIO LATENCY TEST")
    print("----------------------------------")
    print("Sample rate:", SAMPLE_RATE)
    print("Block size:", BLOCK_SIZE)
    print("Block duration:", round(BLOCK_SIZE / SAMPLE_RATE * 1000, 2), "ms")
    print("\nSpeak or sing near your microphone.")
    print("Testing for 15 seconds...\n")

    try:
        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            blocksize=BLOCK_SIZE,
            dtype="float32",
            latency="low",
            callback=audio_callback
        ) as stream:

            print("Microphone started.")
            print("Reported input latency:", stream.latency, "seconds")

            time.sleep(TEST_DURATION)

            print("\nTest completed.")

    except Exception as error:
        print("\nAudio Error:", error)
        return

    if callback_times:
        times = np.array(callback_times)

        print("\n========== RESULTS ==========")
        print("Total audio frames:", total_frames)
        print("Callbacks:", len(times))
        print("Average callback processing:", round(np.mean(times), 4), "ms")
        print("Maximum callback processing:", round(np.max(times), 4), "ms")
        print("Callback status errors:", callback_errors)
        print("Audio block duration:", round(BLOCK_SIZE / SAMPLE_RATE * 1000, 2), "ms")


if __name__ == "__main__":
    main()
