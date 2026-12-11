
import sys
import time
import queue
import threading
from pathlib import Path

import numpy as np
import sounddevice as sd
import matplotlib.pyplot as plt

# ==========================================
# PROJECT IMPORTS
# ==========================================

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

QUEUE_SIZE = 100
ANALYSIS_INTERVAL = 0.10
TEST_DURATION = 20

RMS_THRESHOLD = 0.0005

# ==========================================
# SHARED OBJECTS
# ==========================================

audio_queue = queue.Queue(maxsize=QUEUE_SIZE)

audio_buffer = AudioBuffer(BUFFER_SIZE)

stop_event = threading.Event()

counter_lock = threading.Lock()

callback_errors = 0
dropped_blocks = 0
collection_errors = 0

# ==========================================
# GRAPH VARIABLES
# ==========================================

graph_times = []
graph_frequencies = []

# ==========================================
# MICROPHONE CALLBACK
# ==========================================

def microphone_callback(indata, frames, time_info, status):

    global callback_errors
    global dropped_blocks

    if status:

        with counter_lock:
            callback_errors += 1

    audio_block = indata[:, 0].copy()

    try:

        audio_queue.put_nowait(audio_block)

    except queue.Full:

        with counter_lock:
            dropped_blocks += 1

# ==========================================
# AUDIO COLLECTION THREAD
# ==========================================

def audio_collection_worker():

    global collection_errors

    while not stop_event.is_set():

        try:

            audio_block = audio_queue.get(timeout=0.1)

            audio_buffer.add_samples(audio_block)

        except queue.Empty:

            continue

        except Exception as error:

            with counter_lock:
                collection_errors += 1

            print("Audio collection error:", error)

# ==========================================
# PITCH DETECTOR WARM-UP
# ==========================================

def warmup_pitch_detector():

    print("\nWarming up pitch detector...")

    warmup_start = time.perf_counter()

    sample_count = np.arange(
        BUFFER_SIZE,
        dtype=np.float32
    )

    test_audio = (
        0.2 * np.sin(
            2 * np.pi * 220 * sample_count / SAMPLE_RATE
        )
    ).astype(np.float32)

    for i in range(3):

        start = time.perf_counter()

        frequency = detect_pitch(test_audio)

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        print(
            f"Warm-up {i + 1}: "
            f"Pitch={frequency} | "
            f"Time={elapsed:.2f} ms"
        )

    total_time = time.perf_counter() - warmup_start

    print(
        "\nWarm-up completed in:",
        round(total_time, 2),
        "seconds"
    )

# ==========================================
# GRAPH INITIALIZATION
# ==========================================

def initialize_graph():

    plt.ion()

    fig, ax = plt.subplots(figsize=(11, 5))

    line, = ax.plot(
        [],
        [],
        color="green",
        linewidth=1.8,
        marker=".",
        markersize=4,
        label="Detected Pitch"
    )

    ax.set_title(
        "MELODYMATE AI - LIVE PITCH DETECTION",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xlabel("Time (seconds)")
    ax.set_ylabel("Frequency (Hz)")

    ax.set_ylim(50, 800)

    ax.grid(True, linestyle="--", alpha=0.5)

    ax.legend()

    fig.tight_layout()

    plt.show(block=False)

    return fig, ax, line

# ==========================================
# GRAPH UPDATE
# ==========================================

def update_graph(ax, line, elapsed_time, frequency):

    graph_times.append(elapsed_time)
    graph_frequencies.append(frequency)

    line.set_data(
        graph_times,
        graph_frequencies
    )

    ax.set_xlim(
        max(0, elapsed_time - 20),
        max(20, elapsed_time)
    )

    # Keep the graph range useful for different pitches.
    if graph_frequencies:

        lowest = min(graph_frequencies)
        highest = max(graph_frequencies)

        lower_limit = max(0, min(50, lowest - 30))
        upper_limit = max(800, highest + 30)

        ax.set_ylim(lower_limit, upper_limit)

    ax.figure.canvas.draw_idle()

    plt.pause(0.001)

# ==========================================
# MAIN TEST
# ==========================================

def main():

    global callback_errors
    global dropped_blocks
    global collection_errors

    stop_event.clear()

    with counter_lock:

        callback_errors = 0
        dropped_blocks = 0
        collection_errors = 0

    audio_queue.queue.clear()
    audio_buffer.clear()

    readings = []
    processing_times = []

    graph_times.clear()
    graph_frequencies.clear()

    print("\n======================================")
    print(" MELODYMATE AI - LIVE PITCH TEST")
    print("======================================")

    print("Sample Rate:", SAMPLE_RATE)
    print("Block Size:", BLOCK_SIZE)
    print("Buffer Size:", BUFFER_SIZE)
    print("Test Duration:", TEST_DURATION, "seconds")

    # ======================================
    # WARM-UP
    # ======================================

    warmup_pitch_detector()

    # ======================================
    # INITIALIZE GRAPH
    # ======================================

    fig, ax, line = initialize_graph()

    # ======================================
    # START AUDIO COLLECTION THREAD
    # ======================================

    collector = threading.Thread(
        target=audio_collection_worker,
        daemon=True
    )

    collector.start()

    print("\nSing different notes slowly:")
    print("Sa - Re - Ga - Ma - Pa - Ma - Ga")
    print("Microphone will start now.\n")

    start_time = time.perf_counter()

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

            next_analysis = time.perf_counter()

            while (
                time.perf_counter() - start_time
                < TEST_DURATION
            ):

                audio = audio_buffer.get_latest()

                if audio is not None:

                    rms = float(
                        np.sqrt(np.mean(audio ** 2))
                    )

                    if rms >= RMS_THRESHOLD:

                        processing_start = time.perf_counter()

                        frequency = detect_pitch(audio)

                        processing_time = (
                            time.perf_counter()
                            - processing_start
                        ) * 1000

                        processing_times.append(
                            processing_time
                        )

                        if frequency is not None:

                            readings.append(frequency)

                            elapsed_time = (
                                time.perf_counter() - start_time
                            )

                            print(
                                f"Pitch: {frequency:.2f} Hz | "
                                f"RMS: {rms:.4f} | "
                                f"Processing: "
                                f"{processing_time:.2f} ms"
                            )

                            # GRAPH DISPLAY ONLY
                            update_graph(
                                ax,
                                line,
                                elapsed_time,
                                frequency
                            )

                # Maintain original analysis interval.

                next_analysis += ANALYSIS_INTERVAL

                remaining = (
                    next_analysis - time.perf_counter()
                )

                if remaining > 0:

                    time.sleep(remaining)

                else:

                    next_analysis = time.perf_counter()

    except KeyboardInterrupt:

        print("\nTest stopped by user.")

    except Exception as error:

        print("\nTEST ERROR:", error)

    finally:

        stop_event.set()

        collector.join(timeout=2)

        elapsed = time.perf_counter() - start_time

        with counter_lock:

            errors = callback_errors
            dropped = dropped_blocks
            collection_error_count = collection_errors

        # ==================================
        # FINAL SUMMARY
        # ==================================

        print("\n========== SUMMARY ==========")

        print("Duration:", round(elapsed, 2), "seconds")

        print("Valid readings:", len(readings))

        print("Callback errors:", errors)

        print("Dropped blocks:", dropped)

        print("Collection errors:", collection_error_count)

        if readings:

            print(
                "Average pitch:",
                round(float(np.mean(readings)), 2),
                "Hz"
            )

            print(
                "Median pitch:",
                round(float(np.median(readings)), 2),
                "Hz"
            )

            print(
                "Minimum pitch:",
                round(float(np.min(readings)), 2),
                "Hz"
            )

            print(
                "Maximum pitch:",
                round(float(np.max(readings)), 2),
                "Hz"
            )

            print(
                "Standard deviation:",
                round(float(np.std(readings)), 2),
                "Hz"
            )

        if processing_times:

            print(
                "Average processing time:",
                round(float(np.mean(processing_times)), 2),
                "ms"
            )

            print(
                "Maximum processing time:",
                round(float(np.max(processing_times)), 2),
                "ms"
            )

            print(
                "Minimum processing time:",
                round(float(np.min(processing_times)), 2),
                "ms"
            )

        print("=============================")

        # Keep final graph visible after test.
        plt.ioff()

        if plt.fignum_exists(fig.number):
            plt.show()


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":

    main()
