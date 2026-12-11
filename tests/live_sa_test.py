
import sys
from pathlib import Path
import queue
import numpy as np
import sounddevice as sd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.pitch.pitch_detection import detect_pitch
from src.pitch.sa_detection import AutomaticSaDetector

SAMPLE_RATE = 44100
BLOCK_SIZE = 1024
FRAME_SIZE = 4096

audio_queue = queue.Queue(maxsize=8)
detector = AutomaticSaDetector()
buffer = np.zeros(0, dtype=np.float32)

print("Automatic Sa Detection")
print("Sing your comfortable base note steadily.")
print("Collecting pitch samples for 15 seconds...\n")

def audio_callback(indata, frames, time_info, status):
    try:
        audio_queue.put_nowait(indata[:, 0].copy())
    except queue.Full:
        pass

try:
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        blocksize=BLOCK_SIZE,
        dtype="float32",
        callback=audio_callback
    ):
        import time
        start_time = time.time()

        while time.time() - start_time < 15:
            audio_block = audio_queue.get()
            buffer = np.concatenate((buffer, audio_block))

            if len(buffer) >= FRAME_SIZE:
                frame = buffer[-FRAME_SIZE:]
                buffer = buffer[BLOCK_SIZE:]

                frequency = detect_pitch(frame)

                if frequency is not None:
                    detector.add_pitch(frequency)
                    print(f"Detected: {frequency:.2f} Hz")

    result = detector.detect_sa()

    print("\n--- Sa Detection Result ---")

    if result is not None:
        print("Estimated Sa:", round(result["sa_frequency"], 2), "Hz")
        print("MIDI Note:", result["midi_note"])
        print("Sample agreement:", round(result["confidence"] * 100, 2), "%")
    else:
        print("Not enough valid pitch samples. Please try again.")

except KeyboardInterrupt:
    print("\nTest stopped by user.")
