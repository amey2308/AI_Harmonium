
import sys
import time
import queue
from pathlib import Path

import numpy as np
import sounddevice as sd

# Add project root to Python import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.audio.audio_buffer import AudioBuffer
from src.pitch.pitch_detection import detect_pitch


# ==========================================
# CONFIGURATION
# ==========================================

SAMPLE_RATE = 44100
BLOCK_SIZE = 512
BUFFER_SIZE = 4096

RMS_THRESHOLD = 0.0005

# Process pitch after every 8 blocks.
ANALYSIS_INTERVAL = 8

# Queue transfers audio from microphone callback
# to the main processing loop.
audio_queue = queue.Queue(maxsize=100)

audio_buffer = AudioBuffer(BUFFER_SIZE)

blocks_since_analysis = 0

callback_errors = 0
dropped_blocks = 0


# ==========================================
# MICROPHONE CALLBACK
# ==========================================

def microphone_callback(indata, frames, time_info, status):

    global callback_errors, dropped_blocks

    # Count microphone callback errors.
    if status:
        callback_errors += 1

    # Copy microphone audio.
    audio_block = indata[:, 0].copy()

    # Send audio to processing queue.
    try:
        audio_queue.put_nowait(audio_block)

    except queue.Full:
        dropped_blocks += 1


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    global blocks_since_analysis

    print("\n======================================")
    print("       MELODYMATE AI")
    print("        LIVE PITCH TEST")
    print("======================================")

    print("\nSample Rate:", SAMPLE_RATE)
    print("Block Size:", BLOCK_SIZE)
    print("Buffer Size:", BUFFER_SIZE)
    print("Analysis Interval:", ANALYSIS_INTERVAL)

    print("\nStarting microphone...")
    print("Sing a steady note into your microphone.")
    print("Press CTRL+C to stop.\n")

    last_print_time = 0

    try:

        with sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            blocksize=BLOCK_SIZE,
            dtype="float32",
            latency="low",
            callback=microphone_callback
        ):

            print("Microphone started successfully.\n")

            while True:

                # Get audio from queue.
                try:
                    audio_block = audio_queue.get(timeout=1)

                except queue.Empty:
                    continue

                # Add audio to rolling buffer.
                audio_buffer.add_samples(audio_block)

                blocks_since_analysis += 1

                # Wait until 8 blocks are received.
                if blocks_since_analysis < ANALYSIS_INTERVAL:
                    continue

                blocks_since_analysis = 0

                # Get latest 4096 samples.
                analysis_audio = audio_buffer.get_latest()

                if analysis_audio is None:
                    continue

                # Calculate audio loudness.
                rms = float(
                    np.sqrt(np.mean(analysis_audio ** 2))
                )

                # Run pitch detection only when sound is present.
                if rms < RMS_THRESHOLD:
                    frequency = None

                else:
                    frequency = detect_pitch(analysis_audio)

                # Print output every 0.25 seconds.
                current_time = time.time()

                if current_time - last_print_time >= 0.25:

                    if frequency is not None:

                        print(
                            f"Pitch: {frequency:.2f} Hz | "
                            f"RMS: {rms:.4f}"
                        )

                    else:

                        print(
                            f"No stable pitch | RMS: {rms:.4f}"
                        )

                    last_print_time = current_time

    except KeyboardInterrupt:

        print("\nStopping microphone...")

    except Exception as error:

        print("\nERROR:", error)

    finally:

        print("\n========== TEST SUMMARY ==========")
        print("Callback errors:", callback_errors)
        print("Dropped audio blocks:", dropped_blocks)
        print("=================================")

        print("\nLive pitch test stopped.")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()
